# Linux gfx1151 research patches

**[Business Source License 1.1](LICENSE)** applies to these Tela derivatives. The full pinned license is also in each patch. Preserve it when copying. Check the production conditions before deployment. These experiments target Radeon 8060S only. No model data, SDK, binaries or clips are included.

Set OPT to the absolute path of this directory. Use clean checkouts with LF line endings. Check the [manifest](SHA256SUMS) from this directory with `sha256sum -c SHA256SUMS`. Repeat the builds in separate trees for control and tuned runs. The patch stacks were checked against the pinned sources. The device builds used the corresponding source transformations before distribution packaging. The commands below are adapted for a standard Linux SDK installation and were not rerun as a packaged installer.

## HIP

Use [tela-rocm](https://github.com/renatofrlopes/tela-rocm) at 73581b2b043287d4e8e599a5117ac0303dcda194 and ROCm SDK 10.2.0 with gfx1151 support. Set ROCM_PATH to the SDK root and expose its LLVM tools, libraries and device bitcode as in the [port notes](../gfx1151/README.md). The old kit build script deliberately checks the earlier pin. Use these commands for this revision.

```bash
git apply --check "$OPT/../gfx1151/gfx1151.patch"
git apply "$OPT/../gfx1151/gfx1151.patch"
# Tuned tree only
git apply --check "$OPT/hip-tuning.patch"
git apply "$OPT/hip-tuning.patch"
```

```bash
export CC="$ROCM_PATH/lib/llvm/bin/clang" CXX="$ROCM_PATH/lib/llvm/bin/clang++"
export HIPCXX="$CXX" GPU_TARGETS=gfx1151
cmake -S native -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DTELA_HIP=ON -DTELA_TESTS=ON -DCMAKE_HIP_ARCHITECTURES=gfx1151 \
  -DCMAKE_HIP_COMPILER_ROCM_ROOT="$ROCM_PATH" \
  -DCMAKE_HIP_FLAGS="--rocm-path=$ROCM_PATH -I$ROCM_PATH/include" \
  -DCMAKE_CXX_FLAGS="-I$ROCM_PATH/include" \
  -DCMAKE_EXE_LINKER_FLAGS="-L$ROCM_PATH/lib -Wl,-rpath-link,$ROCM_PATH/lib"
tests=(kernels_linear_w4a8 kernels_linear_int8 conv3d_bf16_matrix vae_dec_attn video_vae_patch_and_conv3d kernels_flash kernels_attn_quad_overflow)
ninja -C build tela-cli "${tests[@]/#/test_}"
for test in "${tests[@]}"; do "build/test_$test" || exit 1; done
unset TUNE_H3 H3_GROUP H3_ATTN
# Tuned render only
export H3_GROUP=8 H3_ATTN=82
```

[HIP tuning](hip-tuning.patch) is an experimental reconstruction from the archived native epilogue generator, with optional timing code retained. Unsetting the variables does not undo the epilogue. Build a separate control without this patch. Do not use this layout on gfx1201 or CUDA. The launch overrides target 6900–7200 rows. Keep TUNE_H3 unset or the instrumentation will rotate variants.

## Vulkan

Use [ajwahab/tela](https://github.com/ajwahab/tela/tree/58cc9c1ddd4f2129b94b3b0ada87240d0c8533a7) at 58cc9c1ddd4f2129b94b3b0ada87240d0c8533a7. Install Vulkan headers, glslc, SPIR-V tools, CMake, Ninja, a C++ compiler, FFmpeg and Mesa RADV with cooperative matrices. [D128](vulkan-d128.patch) applies on its own for shader review. For this H3 test use the [common harness](vulkan-harness.patch) on both sides for the split encoder, tests and optional GPU timing.

```bash
git apply --check "$OPT/vulkan-harness.patch"
git apply "$OPT/vulkan-harness.patch"
# Tuned tree only
git apply --check "$OPT/vulkan-d128.patch"
git apply "$OPT/vulkan-d128.patch"
```

```bash
cmake -S native -B build -G Ninja -DTELA_BACKEND=vulkan -DTELA_TESTS=ON -DCMAKE_BUILD_TYPE=Release
ninja -C build
ctest --test-dir build --output-on-failure
unset H3_TIMES H3_W16
```

Both Vulkan arms passed all eight tests. For a separate first-step diagnostic use H3_TIMES=1 with `--stop-after-step 1 --decode off` and a .safetensors output. H3_W16=1 forces the W8A16 comparison. Check subgroup behavior and register pressure on other devices before widening dispatch.

## Replay

The [HIP arguments](hip-args.json) and [Vulkan arguments](vulkan-args.json) preserve the measured CLI settings with portable paths. From the source root set MODE to hip or vulkan, MODEL_ROOT to a directory containing the [five weights](../weights.sha256) in their model subdirectories, and OUT to a unique directory per arm. Use the same TELA_CACHE for the HIP pair and prime the packed text weights before timing. Run one seed at a time in the [recorded order](runs.csv). For resident rows order denotes request number, with blue replacing red in the second prompt.

```bash
export OPT MODE MODEL_ROOT OUT
python3 - 42 <<'PY'
import json, os, subprocess, sys, time
from pathlib import Path
e = os.environ
args = json.loads((Path(e['OPT']) / (e['MODE'] + '-args.json')).read_text())
args[3] = e['MODEL_ROOT']
args[args.index('--seed') + 1] = sys.argv[1]
out = Path(e['OUT']) / (sys.argv[1] + '.mp4')
out.parent.mkdir(parents=True, exist_ok=True)
if out.exists():
    raise FileExistsError(out)
args[-1] = str(out)
start = time.monotonic()
subprocess.run(args, check=True)
print(time.monotonic() - start)
PY
```

Compare MP4 hashes and use FFmpeg streamhash with both audio and video, with and without stream copy. Encoders, drivers and build differences can affect hashes across systems. See [results](README.md).
