# MiniMax H3 on Radeon 8060S · two ways to reduce render time

[日本語](README.ja.md) · [19 measurements and hashes](runs.csv) · [Patches and build notes](BUILD.md) · [Earlier runs](../README.md)

**On Linux, the tuned HIP build averaged 99.47 seconds per clip. The Vulkan build finished in 186.22 seconds without loading ROCm.** The most effective individual change was in Vulkan attention. Keeping partial outputs in registers saved about 48 seconds per clip.

These are local experiments on a GMKtec EVO-X2 with a Ryzen AI Max+ 395, integrated Radeon 8060S (gfx1151) and 128 GB RAM. Both start from community forks. Neither result describes the official CUDA release.

## What changed across three seeds?

| Mode | Control mean | Tuned mean | Time saved | DiT mean, before → after |
|---|---:|---:|---:|---:|
| HIP, new process with packed weights cached | 103.431 s | 99.474 s | 3.83% | 79.854 → 75.786 s |
| Vulkan, new process | 233.903 s | 186.218 s | 20.39% | 188.285 → 140.676 s |
| HIP, running server, separate prompt sequence | 90.060 s | 86.142 s | 4.35% | 79.698 → 75.825 s |

| Seed | HIP control → tuned (s) | Vulkan control → tuned (s) |
|---|---:|---:|
| 42 | 103.102 → 99.291 | 233.426 → 185.936 |
| 43 | 103.600 → 99.321 | 233.828 → 186.343 |
| 44 | 103.590 → 99.811 | 234.454 → 186.375 |

For each backend, **all three MP4 pairs matched byte for byte**. We also checked encoded packets, decoded video and audio and browser playback. HIP and Vulkan produced different outputs from one another. These checks measure regression within a backend. They do not establish relative quality.

In our [earlier ComfyUI 0.50.0 run](../README.md), seed 42 took 215.51 s including startup. Vulkan now took 185.94 s for that seed. This is a historical reference with different scheduling, precision paths and cache state. The 20.39% above compares the two current Vulkan builds. Our older Vulkan result of 547.90 s also used different code and precision.

## Where the time went

**HIP.** On [tela-rocm v0.6.1-rocm.1](https://github.com/renatofrlopes/tela-rocm/tree/73581b2b043287d4e8e599a5117ac0303dcda194) both arms include our Linux gfx1151 port. We kept the alternating WMMA row layout through scale lookup and output staging outside the branched path, grouped eight row tiles and selected eight waves with two stages for dense attention. The epilogue alone did not win the first screen. The gain belongs to the combination. With an empty packed-weight cache one tuned run took 114.644 s, including 17.697 s for the prompt.

**Vulkan.** Both builds use [ajwahab’s branch](https://github.com/ajwahab/tela/tree/58cc9c1ddd4f2129b94b3b0ada87240d0c8533a7), Mesa RADV 26.2.4, our split NVFP4 AWQ loader changes and the same W8A8 projection path. The shader replaces a 32 KiB shared output buffer with per-lane accumulation and changes the output stores. On the first step, D128 attention fell from 12.735 to 6.500 s across 50 blocks. Total DiT step time fell from 23.159 to 17.116 s with identical video and audio tensors. W8A16 with the tuned shader took 27.026 s and changed those tensors. The four large W8A8 projections now account for about 9.84 s per step. GPU marker intervals may include adjacent work. We did not measure register spills. Dynamic linking and sampled process maps showed RADV and no HIP, HSA or rocBLAS dependency.

## Measurement boundaries

FL2VA INT8, Qwen3-VL NVFP4 AWQ, Turbo LoRA 1.0, dense attention, Euler, CFG 1, shifts 6/3, eight explicit steps, 864 × 480, 56 frames at 24 fps and generated stereo AAC at 32 kHz. [Weight hashes](../weights.sha256). CLI wall time includes process startup and saving. GPU timestamps were off during full renders. HIP control ran first on 42 and 44, Vulkan control first on 43. OS caches and temperature were not controlled.

The separate server test repeated seed 42 with a red mug, a blue mug and the red mug again. All requests missed the prompt cache. Server startup (10.319 / 11.826 s) is excluded. Control and tuned servers ran in separate sessions. Three observations per arm on one device are too few to predict other resolutions or GPUs.
