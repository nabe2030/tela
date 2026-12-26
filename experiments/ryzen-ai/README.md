# MiniMax H3 on AMD Ryzen AI Max+ 395

[Project overview](../../README.md) · [日本語](README.ja.md) · [Measurements](results.csv) · [Weight hashes](weights.sha256)

Can the integrated Radeon 8060S generate a video with sound? **Yes, in both pipelines tested.** ComfyUI on ROCm finished in 3 min 36 s. A locally modified Vulkan fork of tela needed 11 min 56 s. Neither stock [tela v0.6.1](https://github.com/sfumato-ai/tela/tree/v0.6.1) nor the unmodified Vulkan branch produced this Vulkan result.

![Time from process start to saved video and sampled device memory](comparison.svg)

| One fresh process per pipeline | Elapsed | Sampled peak device VRAM |
|---|---:|---:|
| [ComfyUI 0.50.0](https://github.com/Comfy-Org/ComfyUI/tree/908b255d84823bcd8449ce149bdd1ef3706a6490) · PyTorch 2.14.0 · ROCm 10.2.0 | 215.51 s | 41.23 GiB |
| [ajwahab/tela 1557fc3](https://github.com/ajwahab/tela/tree/1557fc37d82a73f28f82c69f27d75a2aff3c1908) · reports 0.5.26 · local patches · Mesa RADV 26.2.4 | 716.24 s | 26.51 GiB |

The Vulkan run took **3.32× as long**. Its sampled device peak was **14.72 GiB lower**. This APU shares system memory. The device counter, polled about every 250 ms, includes other allocations and cannot establish total RAM requirements.

## One rainy window, two renders

> A red ceramic mug on a wooden table beside a window. A slow camera push in. Leaves move outside. Gentle rain sounds.

GMKtec EVO-X2, Ryzen AI Max+ 395, Radeon 8060S (gfx1151), 128 GB system memory, Linux, 26 December 2026. Text only, seed 42, FL2VA INT8, Qwen3-VL NVFP4 AWQ, INT8 video VAE, FP32 audio VAE, Turbo 8-step LoRA at 1.0, Euler, CFG 1, video/audio shifts 6/3. Both MP4s decoded fully at 864 × 480, 56 frames at 24 fps (2.33 s), with generated stereo AAC at 32 kHz.

Each timer includes startup, loading, generation and saving through completion. OS caches were uncontrolled. The Vulkan run also saved a recovery latent. ComfyUI used its simple scheduler and Vulkan used explicit knots. Matching seeds and files do not guarantee matching noise or numerics. The compositions and motion differed. One pair cannot establish a quality winner, repeatability or warm throughput. The [Spark warm medians](../spark/README.md) and [dual 4060 Ti throughput](../4060ti/README.md) answer different questions.

## What it took to finish

1. The experimental backend from [closed PR #524](https://github.com/sfumato-ai/tela/pull/524) passed synthetic tests but expected a fused gate_up_proj tensor. Our encoder stores gate and up separately. Local changes handled the split projections, FP4 nibble order, tiled block scales and projection/input scales. A synthetic GEMM check gave relative L2 error 0.00163. Eight test suites passed. Full-model numerical agreement remains unverified.
2. A subsequent attempt hit VK_ERROR_DEVICE_LOST after about 681 s. The compute ring recovered automatically. We reduced video tile batches to two and split VAE command submissions at barriers. The next render completed. The table excludes the failed attempt. One retry does not establish a permanent fix.
3. The DiT stage alone took **652.05 s**, about **91%** of elapsed time. Next we would time attention and INT8 projections separately. The evidence does not yet identify a specific slow kernel.

This independent report by nabe2030 covers a local experimental build. The patch is not included here. It demonstrates neither official AMD support nor a tela HIP benchmark.
