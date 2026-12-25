# MiniMax H3 on NVIDIA DGX Spark (GB10)

[Overview](../../README.md) · [Measurements in run order](results.csv) · 25 December 2026

For one text-to-video prompt with generated stereo audio, the warm median fell from **47.895 s to 22.133 s**. The ratio of medians was 2.164×. That saved 25.762 s per clip at the median.

| Seed | Request | ComfyUI 0.46.0 (s) | tela 0.5.26 (s) |
|---:|---|---:|---:|
|42|First|52.188|22.104|
|43|Warm|46.371|22.111|
|44|Warm|46.863|22.365|
|45|Warm|48.628|22.133|
|46|First|51.921|22.611|
|47|Warm|47.895|22.124|
|48|Warm|48.149|22.363|

## What we matched

> A red ceramic mug on a wooden table beside a window. A slow camera push in. Leaves move outside. Gentle rain sounds.

Both engines ran one at a time in the same isolated Kubernetes GPU Pod. We built [tela v0.5.26](https://github.com/sfumato-ai/tela/tree/v0.5.26) from source for ARM64, CUDA target 121, CUDA 13.0.88, GCC 13.3 and driver 580.178.04.

- Same verified FL2VA pruned INT8 ConvRot checkpoint, NVFP4 AWQ Qwen3-VL, INT8 visual VAE, FP32 audio VAE and Turbo 8 LoRA at strength 1. No reference inputs.
- Dense attention, Euler, basic guidance, video/audio shifts 6/3, 864×480, 56 frames at 24 fps. ComfyUI used LoraLoaderModelOnly, MiniMaxH3SigmaShift and eight simple scheduler steps on a 1,000-point grid.
- Key tela settings were `--quant dit=int8 --quant text=nvfp4a8 --quant vae-video-dec=int8 --spark off --encode-cache off --sampler euler --cfg 1.0 --shift 6/3`. The folded LoRA and explicit schedule used the same strength and sampling points as ComfyUI. Knots matched to six decimals, `1.0,0.976744,0.947368,0.909091,0.857143,0.782609,0.666667,0.461538,0.0`.

## Timing and limitations

We timed each local API request through the first completion response, polling every 250 ms. This includes file creation. Transfers, validation, external queueing and thermal pauses were outside the timer. Each engine had two pauses of about a minute. Sustained throughput may differ.

For seeds 42–45 we ran tela first, then ComfyUI. For 46–48 we reversed the order. Each block started a fresh server per engine. In the CSV, label identifies the process, ready_s is its startup time repeated on each row, and wall_s is the request time. Median first requests including startup took 56.451 s and 28.545 s for ComfyUI and tela respectively. The OS file cache could persist. An earlier ComfyUI render completed but the harness failed to parse a cleanup response. We excluded that trial and reran the block.

ComfyUI kept its resident model cache. tela kept all 50 blocks resident and used CUDA Graph with no prompt cache hits. Kernel implementations, LoRA application, random noise and codecs may differ even with matched seeds. This is one workload with five warm pairs.

All 14 files decoded with PyAV as H.264 video and 32 kHz stereo AAC. Audio levels varied considerably. For seed 45, audio RMS was 0.057990 on ComfyUI and 0.005709 on tela. We did not review perceptual quality, sync or prompt fidelity. The timing result alone cannot establish workflow interchangeability.
