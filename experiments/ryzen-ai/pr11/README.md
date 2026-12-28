# MiniMax H3 on Radeon 8060S · 9.93× faster after PR #11

[日本語](README.ja.md) · [All ten runs and hashes](runs.csv) · [Developer discussion](https://github.com/renatofrlopes/tela-rocm/pull/11#issuecomment-8159153003) · [Research home](../../../README.md)

**29 December 2026** · A 56-frame video of a red mug by a rainy window took 16 minutes 40 seconds to render on the integrated GPU in my EVO-X2. After [tela-rocm PR #11](https://github.com/renatofrlopes/tela-rocm/pull/11) merged, the same shot took 1 minute 41 seconds. All ten MP4 files matched byte for byte, including the generated audio.

I compared the unmodified first parent [`7c53588`](https://github.com/renatofrlopes/tela-rocm/commit/7c535884ec8cfe3ec43a189380d0da762547e5e8) with the merge [`a1be8f3`](https://github.com/renatofrlopes/tela-rocm/commit/a1be8f3ffa9548b448c7123bdb9d077b69e4419c) in the community ROCm fork. My [earlier tuned HIP build](../optimization/README.md) already used native matrix operations and averaged 99.47 seconds in a separate experiment. The gain here is relative to the fork's generic implementation on gfx1151.

![Warm end-to-end median on the 8060S fell from 1,000.33 s to 100.74 s](comparison.png)

## Where the 15 minutes went

| Time in seconds | Before | After | Speedup |
|---|---:|---:|---:|
| First render with empty build cache | 1,006.491 | 110.241 | 9.13× |
| **Warm end-to-end median** | **1,000.332** | **100.743** | **9.93×** |
| Prompt encoding | 4.773 | 4.547 | 1.05× |
| Sampling | 889.766 | 79.641 | 11.17× |
| Decoding | 97.354 | 8.173 | 11.91× |

Sampling alone saved about 810 seconds. Decoding saved another 89. The warm end-to-end reduction was **89.93%**. Each phase has its own median, so the rows do not add up to total wall time.

My patch uses the GPU's native wave matrix multiply-accumulate (WMMA) instructions on gfx1151. In a separate one-step trace, I mapped the kernels that ran to their compiled code. Three INT8 matrix multiplication variants and one dense attention variant contained `v_wmma_i32` only in the merged build. The timed runs excluded profiling.

## How I measured it

I launched a fresh CLI process for each render, timing startup through file write and exit. Each build started with its own empty packed-weight cache. I ran before/after first, then reversed the order in each successive pair. The four warm runs per build ranged from 999.891 to 1,000.724 seconds before and 100.686 to 101.180 seconds after. I left the OS page cache alone. Setup, cooldown and validation were outside the timer.

- GMKtec EVO-X2, Ryzen AI Max+ 395, Radeon 8060S, Linux x86-64, ROCm 10.2 SDK packages, Release builds for gfx1151.
- MiniMax H3 FL2VA INT8, INT8 video decoder, Qwen3-VL NVFP4 weights with the same BF16 fallback on both builds. Dense attention, eight-step Turbo LoRA, Euler, CFG 1.0, seed 42. Prompt cache and graph capture disabled.
- 864 × 480, 56 frames at 24 fps (2.33 seconds), generated 32 kHz stereo audio.

> A red ceramic mug on a wooden table beside a window. A slow camera push in. Leaves move outside. Gentle rain sounds.

This tests repeatability for one prompt and seed. Longer clips, other GPUs and sparse attention need separate measurements. The video-only LoRA left audio unguided. Matching hashes show identical output for this test, without judging sound quality.
