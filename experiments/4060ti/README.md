# Two independent H3 renders on two RTX 4060 Ti cards

[Summary](../../README.md) · [Data](results.jsonl) · [Runner](bench.py) · [Decoded output checks](compare.py)

## Environment

- One Linux x86-64 Kubernetes Pod, two 16 GB RTX 4060 Ti cards, both observed at PCIe Gen4 x8. NVIDIA driver 615.71.09 and [tela v0.5.26](https://github.com/sfumato-ai/tela/releases/tag/v0.5.26) cu128. Python 3.12, FFmpeg and ffprobe 5.1.9, cgroup v2.
- 100 GiB Pod memory limit, 64 GiB requested. Peak cgroup memory including file cache was 70.32 GiB. The sampled maximum after subtracting inactive file pages was 19.35 GiB. No OOM events. GPU memory samples reached 15,500 MiB and 15,492 MiB. The first run kept 38 of 50 DiT blocks resident.
- [Comfy-Org/MiniMax-H3 at the tested revision](https://huggingface.co/Comfy-Org/MiniMax-H3/tree/7361244d1a5a44bb6d1b3e72b9b2fe3d7bba968e). Obtain the following files under their upstream terms. Preserve this layout under /models.

```text
diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors
text_encoders/qwen3vl_32b_minimax_h3_int8_convrot.safetensors
vae/minimax_h3_video_vae_int8_convrot.safetensors
vae/minimax_h3_audio_vae_fp32.safetensors
loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors
```

## Repeat the measurements

The public runner uses binaries on PATH and an existing model directory. It preserves the original render arguments, including the synthetic prompt, Euler schedule, CFG 1, shift 6/3, eight knots and generated audio. The example [Pod spec](pod.example.yaml) expects a prepared image, a populated volume and an NVIDIA device plugin. Substitute your image and claim before using it. No service or credentials are needed. The example is a portable adaptation of the measured setup.

Run from a fresh writable directory inside the Pod. Keep the runner files in /bench and use an empty /tmp for each complete experiment. Verify the downloaded weights first. Leave Python assertions enabled.

```sh
cd /tmp
python /bench/bench.py doctor
python /bench/bench.py 5
python /bench/compare.py > checked.jsonl
python /bench/summary.py checked.jsonl
```

To check the published measurements without a GPU, run `python summary.py results.jsonl` in this directory.

## Interpretation

Each trial runs GPU 0, GPU 1, then both concurrently with the same respective seeds. Seeds are 42–51. Each invocation starts a new CLI process with OS caching available. Serial time is the sum of the two CLI times in that trial. Parallel time ends when both processes finish. The ratio uses the medians of these five sums and five finish times. Fixed ordering may favor the parallel runs through caching. Polling every 350 ms plus monitoring time limits precision. FFmpeg decode checks run outside the timed interval.

Each JSON line describes a timed run. The paired rows contain two device entries and per-stream match flags in video, audio order. The flags compare decoded FFmpeg hashes on the same GPU for the same seed. The optional gray_sd_mad values summarize gray-level variation and mean absolute frame differences at 48×27. They do not measure perceptual quality. No source media or weight files are distributed.
