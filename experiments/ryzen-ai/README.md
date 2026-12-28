# MiniMax H3 on Ryzen AI Max+ 395 · two tela-rocm releases compared

[日本語](README.ja.md) · [Project](../../README.md) · [Eleven completed runs](results.csv) · [Weight hashes](weights.sha256)

**29 Dec 2026 · [Radeon 8060S renders MiniMax H3 9.93× faster after tela-rocm PR #11](pr11/README.md)** · Warm median fell from 1,000.33 s to 100.74 s. All ten MP4s matched byte for byte.

## Radeon 8060S · 99.47 s with HIP and 186.22 s with Vulkan

Across three seeds, mean time to save 56 frames with sound fell by 3.83% on HIP with cached packed weights and 20.39% on Vulkan. All six before/after MP4 pairs matched byte for byte.

[Paired results](optimization/README.md) · [Patches and build notes](optimization/BUILD.md) · [CSV](optimization/runs.csv)

## 27 December 2026 · Linux update

**[v0.6.1-rocm.1](https://github.com/renatofrlopes/tela-rocm/releases/tag/v0.6.1-rocm.1) reproduced the previous release’s video and audio exactly** with our local Radeon 8060S (gfx1151) port of the community fork. Both releases used the same settings below with graph replay and prompt caching off. Each timing covers a fresh process through saving the clip. DiT time is part of the total.

| Packed text weights | v0.5.26-rocm.2 | v0.6.1-rocm.1 | New DiT |
|---|---:|---:|---:|
| Created | 108.124 s | 110.684 s | 78.976 s |
| Hit 1 | 103.123 s | 110.385 s | 79.445 s |
| Hit 2 | 103.361 s | 103.126 s | 79.645 s |

The two cache hits averaged 103.242 s on the previous release and 106.755 s on the new one. On the new release, loading the packed weights took 7.56 s then 4.34 s, while DiT times differed by 0.20 s. Two hits per version, one seed and uncontrolled OS caches leave the timing difference inconclusive.

All three new clips matched the previous graph-off run in encoded video and audio packets, decoded frames and audio samples. The MP4 comment changed only in `tela_version`, so the file hashes differ.

**W4A8 split test.** The H3 run used an INT8 DiT. We separately checked the [PR #5 fix](https://github.com/renatofrlopes/tela-rocm/pull/5) with `test_kernels_linear_w4a8`. At M = 25, 42, 65 and 129, relative L2 between one and four groups was zero. The maximum error against the reference was 0.002420 (limit 0.006). Seven selected tests exited successfully. The optional Flash golden comparison was skipped.

**Reproduction notes.** The [existing patch](gfx1151/README.md) applies unchanged. The public helper is pinned to the older release. In a separate copy use `73581b2b043287d4e8e599a5117ac0303dcda194` for both checkout and build pin, and `8f8189edd2625f345e07a18c42a45272bf90a0fd` for the expected staged tree. Retain the checks. Set CC to the SDK’s clang for C and add `kernels_linear_w4a8` to the test list. We built in a Linux container using explicit relocated GCC 15 paths, ROCm SDK 10.2.0, Clang 24, CMake and Ninja.

## 26 December · previous release vs ComfyUI and Vulkan

**A local Linux port of tela-rocm took 108.12 seconds to generate a 2.33-second video with stereo sound.** ComfyUI on the same Radeon 8060S took 215.51 seconds. That is 49.8% less elapsed time for this prompt and seed. Both clocks include startup, model loading, generation and saving. The HIP run built its packed text-weight cache from scratch.

![Seconds per clip, with startup included](comparison.svg)

We initially measured only a Vulkan fork and withdrew that preliminary comparison. Testing HIP changed the conclusion. These are independent experiments by nabe2030 with modified community forks. The [official tela release](https://github.com/sfumato-ai/tela/tree/v0.6.1) did not produce these AMD results. The [gfx1151 HIP patch and Linux replay guide](gfx1151/README.md) are available under BUSL-1.1. Vulkan changes are separate.

## Where the time went

The [HIP fork at 98c0c64](https://github.com/renatofrlopes/tela-rocm/tree/98c0c6480c4ca6c460a7c36ad92d1b940fb9a2b6) reports tela 0.5.26 and targets Windows and RDNA 4. On Linux with ROCm SDK 10.2.0 we adapted the matrix operations for gfx1151. Our first compatibility build passed targeted tests but timed out after 30 minutes without a clip. That attempt gives no completed baseline time.

1. **INT8 matrix multiplication.** The first port shuffled partial sums between lanes on every multiply. Loading the full 16-byte operand from shared memory and keeping alternating rows in registers until the reduction finished brought the compiler-reported vector register spill count from 1,115–1,154 to zero across ten kernel variants.
2. **Dense attention.** We applied the same layout to query-key scores and probability-value products. In two separate one-step diagnostics, 52 dense attention calls fell from 10.56 to 2.49 seconds. The two diagnostic MP4s matched byte for byte. We then repeated the comparison with all eight steps.

| Full run in execution order | Packed weights | Graph | DiT | Wall |
|---|---|---|---:|---:|
| Linear + attention | Created | Off | 79.30 s | **108.12 s** |
| Linear + attention | Reused | Off | 79.76 s | 103.12 s |
| Linear only | Reused | Off | 145.34 s | 168.56 s |
| Linear + attention | Reused | Off | 79.93 s | 103.36 s |
| Linear + attention | Reused | On | 79.87 s | 102.87 s |

**Attention saved about 65 seconds** between otherwise matched runs. Graph replay changed the observed time by less than half a second. Every row used a fresh process with prompt caching off. All five had identical encoded video and audio streams and identical decoded frames and samples. The graph flag changed the MP4 comment and file hash. Output equivalence applies within these HIP runs only.

## What happened with Vulkan?

The [Vulkan fork at 1557fc3](https://github.com/ajwahab/tela/tree/1557fc37d82a73f28f82c69f27d75a2aff3c1908) needed local changes to load split projections in the NVFP4 encoder. After a device timeout we also reduced video tile batches and split VAE submissions. On RADV 26.2.4 the first success took 716.24 s. Keeping attention intermediates in registers reduced that to 547.90 s with an identical MP4. The diffusion transformer alone still took 484.38 s. The Vulkan path used INT8 weights with 16-bit activations. The HIP kernels used INT8 matrix operations. These two implementations cannot establish a general speed ratio between APIs.

## Test conditions · 26 December 2026

> A red ceramic mug on a wooden table beside a window. A slow camera push in. Leaves move outside. Gentle rain sounds.

GMKtec EVO-X2, Ryzen AI Max+ 395, integrated Radeon 8060S, 128 GB system memory, Linux. [ComfyUI 0.50.0](https://github.com/Comfy-Org/ComfyUI/tree/908b255d84823bcd8449ce149bdd1ef3706a6490), PyTorch 2.14.0, ROCm 10.2.0. FL2VA INT8, Qwen3-VL NVFP4 AWQ (HIP dequantized to BF16), INT8 video VAE, FP32 audio VAE, Turbo 8-step LoRA at 1.0, seed 42, Euler, CFG 1, shifts 6/3. Dense attention, 864 × 480, 56 frames at 24 fps, generated stereo AAC at 32 kHz. ComfyUI used simple scheduling. Both forks used explicit knots.

One historical ComfyUI run, one seed, uncontrolled OS caches and fixed test order. The Vulkan workflow also saved a recovery latent. Sampled device memory covers the entire GPU on a shared-memory APU. Matching weights and seeds do not align noise or guarantee equal visual quality. The [Spark warm median](../spark/README.md) and [dual 4060 Ti throughput](../4060ti/README.md) measure different workloads.
