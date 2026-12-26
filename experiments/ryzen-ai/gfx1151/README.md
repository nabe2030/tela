# Radeon 8060S · Linux gfx1151 patch and H3 replay

[日本語](README.ja.md) · [Measurements](../README.md) · [Patch](gfx1151.patch) · [License](LICENSE) · [Checksums](SHA256SUMS)

**BUSL-1.1** applies to this modified work. Tela © 2026 ScrapeGraphAI Inc. (Sfumato AI). Based on [renatofrlopes/tela-rocm at 98c0c64](https://github.com/renatofrlopes/tela-rocm/tree/98c0c6480c4ca6c460a7c36ad92d1b940fb9a2b6), locally modified by nabe2030. Keep the full license with copies and retain upstream notices. The [pinned terms](https://github.com/renatofrlopes/tela-rocm/blob/98c0c6480c4ca6c460a7c36ad92d1b940fb9a2b6/LICENSE) permit modification, redistribution and non-production use. Production has separate conditions and exclusions. The stated change date is 2030-12-07, with Apache-2.0 as change license. [Model terms](https://huggingface.co/MiniMaxAI/MiniMax-H3) and third-party licenses are separate. No weights, SDK, executables or generated clips are included.

**Use a disposable, dedicated Linux checkout targeting gfx1151 only.** This is the eight-file research patch used for the 108.12 s result. It removes the Windows launch profiler, changes HIP INT8 and attention code that is shared with gfx12, and adds a Linux placement-new/delete workaround for the SeedVR2 build. Do not use this tree for Windows, CUDA or other GPUs. SeedVR2 inference was not tested. The other edits implement FP16/BF16 and signed/mixed INT8 matrix operations and adapt convolution and W4A8 call sites.

## 1. Prepare the GPU environment

Use an isolated x86-64 Linux GPU container with AMD device access, including /dev/kfd and the render node. Expose one Radeon 8060S. Confirm gfx1151 with rocminfo or the platform inventory. The tested machine had 128 GB shared memory. Its device counter alone cannot size the host. Allow about 40 GiB for the five existing weights plus scratch for the SDK, build and a 13.88 GiB packed encoder cache. We observed about 42 GiB of scratch with two caches. Leave headroom.

Use Bash, Git, CMake ≥3.28, Ninja, Python ≥3.11, coreutils, GCC 15 C++ development files, FFmpeg with libx264/AAC and ffprobe. Our Linux ROCm SDK 10.2.0 environment used Clang 24, HIP runtime and device bitcode, hipBLAS, hipBLASLt and hipCUB with CMake configs. The measured SDK came from AMD's core, devel, libraries and device-gfx1151 wheels. Use a complete prepared SDK prefix with development links resolved. The helper assumes standard system C++ headers and libraries. The original container used a relocated GCC sysroot. Avoid spaces in the SDK path. No host installation is performed.

## 2. Get and verify the source

Start in an empty working directory. The commands below use Bash. Inspect the patch and scripts before running them.

```bash
set -euo pipefail
git clone --depth 1 https://github.com/nabe2030/tela.git report
KIT="$PWD/report/experiments/ryzen-ai/gfx1151"
(cd "$KIT" && sha256sum -c SHA256SUMS)
git init engine
cd engine
git remote add origin https://github.com/renatofrlopes/tela-rocm.git
pin=98c0c6480c4ca6c460a7c36ad92d1b940fb9a2b6
git fetch --depth 1 origin "$pin"
git checkout --detach "$pin"
git apply --index --check "$KIT/gfx1151.patch"
git apply --index "$KIT/gfx1151.patch"
bash "$KIT/build.sh" --check-only
```

The last command verifies the pinned commit, staged Git tree, tracked working files and original license. Expected tree `88e659ea869907ae305079c9ec69759b8e59610c`. Keep the changes staged. Use a fresh checkout if the check fails.

## 3. Build and test

```bash
export ROCM_PATH=/opt/rocm  # adjust to the prepared SDK
export HIP_PATH="$ROCM_PATH"
export PATH="$ROCM_PATH/lib/llvm/bin:$ROCM_PATH/bin:$PATH"
export LD_LIBRARY_PATH="$ROCM_PATH/lib:$ROCM_PATH/lib/llvm/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
JOBS=4 bash "$KIT/build.sh" 2>&1 | tee build.log
```

[build.sh](build.sh) creates a new build-gfx1151 directory. The [matrix test](check.hip) compares 3 × 4096 integer results exactly, then 256 FP16 and 256 BF16 results on integer inputs within absolute error 0.0002. The script builds tela-cli and six test executables covering INT8 linear, convolution, VAE, flash and attention overflow. Inspect skips. Optional FlashAttention golden data was absent in our run. The original tests were staged across development builds. This helper runs them together against the final patch.

## 4. Render with your own authorized weights

Keep the same shell and engine directory. Set MODELS to a read-only model root. See [the five SHA-256 values](../weights.sha256). Use the following subdirectories.

```text
diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors
text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors
loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors
vae/minimax_h3_video_vae_int8_convrot.safetensors
vae/minimax_h3_audio_vae_fp32.safetensors
```

```bash
MODELS=/models
RUN=$(mktemp -d "$PWD/h3-run.XXXXXXXX")
echo "$RUN"
build-gfx1151/tela doctor --models "$MODELS" --json
python3 "$KIT/replay.py" "$MODELS" "$RUN/first" --cache "$RUN/cache" --dry-run
python3 "$KIT/replay.py" "$MODELS" "$RUN/first" --cache "$RUN/cache"
python3 "$KIT/replay.py" "$MODELS" "$RUN/reuse" --cache "$RUN/cache"
python3 "$KIT/replay.py" "$MODELS" "$RUN/auto" --cache "$RUN/cache" --graph-auto
```

[replay.py](replay.py) checks all five files before each timed process. This can warm OS caches. The dry run only prints arguments. The first run creates the packed weight cache, the second reuses it, and the optional third allows automatic graph selection. Prompt caching stays off. Confirm packed versus cache_hit and actual graph selection in run.log. The fork emulates sm_86 feature gates on HIP. Each process has a 600 s limit. Monitor temperature externally. Preserve the output directory before releasing ephemeral storage.

Expect command.json, run.log, video.mp4 and result.json per success. Timing spans process launch through exit. Verify 56 frames at 864×480 and 24 fps with stereo 32 kHz AAC. Audio hashing trims trailing decoder padding to the reference 74,400 samples per channel. The reference video stream SHA-256 is `05a069b6c9bc6085d4db267707204d337d811a8eae304965fa1c346ba280c132` and audio is `58b6994fca4dee91864119a087feba2a8378ec5603c067986e8c5b577ea1ca6b`. Library versions, codecs and hardware can change output. Compare the [recorded runs](../results.csv) with the same cache state.

## Validation boundary

We verified that applying this distribution reproduces all eight measured source files byte for byte, checked the shell and Git tree, and matched both replay argument sets to the archived commands apart from paths. The GPU timings came from the original experiment. We have not rerun the packaged helpers end to end on another GPU environment. No performance or portability guarantee.
