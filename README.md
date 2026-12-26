# MiniMax H3 benchmarks on DGX Spark and dual RTX 4060 Ti GPUs

> **Unofficial project by nabe2030.** This repository is independent of Sfumato AI and has no official endorsement. [Official tela source and releases → sfumato-ai/tela](https://github.com/sfumato-ai/tela)

[日本語](README.ja.md) · [DGX Spark results](experiments/spark/README.md) · [RTX 4060 Ti setup](experiments/4060ti/README.md) · [Measurements](experiments/4060ti/results.jsonl) · [Next experiments](PLAN.md)

## MiniMax H3 on AMD Ryzen AI Max+ 395

[Read the Radeon 8060S experiment](experiments/ryzen-ai/README.md) · [Measurements](experiments/ryzen-ai/results.csv)

One 2.33 s clip with stereo audio took **215.51 s on ComfyUI ROCm** and **716.24 s on a locally patched tela Vulkan fork**. The Vulkan run used 14.72 GiB less at the sampled device peak. Each measurement includes startup. This independent experiment used an unmerged backend and one seed.

## Moon Fairy dance · tela v0.6.1 on DGX Spark

[**Play the blind comparison · Framevote 004 ↗**](https://framevote.nabe2030.workers.dev/?round=004) · [Method and timings](experiments/spark/v0.6.1/README.md)

[![Moon Fairy · Round 004](experiments/spark/v0.6.1/moon-004.jpg)](https://framevote.nabe2030.workers.dev/?round=004)

[What changed in v0.6.1?](experiments/spark/v0.6.1/README.md#what-changed-from-v060) H3 image upscaling and audio trimming fixes, parallel tokenization and revised GPU memory accounting. All 12 landscape MP4s matched v0.6.0 byte for byte on DGX Spark. The dance is a separate test.

Compare two AI-generated clips and switch the audio. Voting is optional. For this single first request per engine, ComfyUI took 113.767 s and tela took 48.239 s after startup.

## DGX Spark · One MiniMax H3 clip in 22.13 seconds · 25 December 2026

On one GB10, **tela cut median generation time by 53.8%**, from 47.895 s to 22.133 s. It finished sooner on all five warm seeds. We used the same weights and text prompt for both engines.

| Request to file completion, median | ComfyUI 0.46.0 | tela 0.5.26 |
|---|---:|---:|
| Warm, five requests each | 47.895 s | 22.133 s |
| First after server readiness, two each | 52.055 s | 22.358 s |

Each clip ran for 2.33 s with stereo audio at 864×480, 56 frames, 24 fps and eight Turbo steps. All 14 files decoded. Audio levels varied and we have yet to assess visual quality, sound quality or sync. This test covers one short text prompt.

[Method, prompt and limitations](experiments/spark/README.md) · [All 14 measurements](experiments/spark/results.csv)

## What is tela?

[Sfumato AI’s tela](https://github.com/sfumato-ai/tela/tree/v0.5.26) is a C++20 and CUDA inference engine. [MiniMax H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) is the model we ran with it. Once the weights are in place, `tela render` can turn a prompt into a video with stereo audio. The same engine can run as a [local HTTP server](https://github.com/sfumato-ai/tela/blob/v0.5.26/docs/cli.md) or connect to [ComfyUI](https://github.com/sfumato-ai/tela/tree/v0.5.26/comfyui).

What drew us to tela was how it handles a model larger than one card’s memory. On the first run, **38 of 50 transformer blocks stayed on the GPU**. The engine streamed the remaining 12 as needed. That let us run one H3 job on each 16 GB card. How much time would we save by running both jobs at once?

## Dual RTX 4060 Ti · 65.96 s → 37.59 s for two clips · 25 December 2026

**Two RTX 4060 Ti 16 GB cards finished two independent clips in 37.59 seconds concurrently, versus 65.96 seconds sequentially.** This gives **1.75× throughput** or 43% less elapsed time for the pair. Each process used one GPU. We have yet to measure a single clip split across both cards.

![Median wall time for two clips. Sequential 65.96 s, concurrent 37.59 s.](experiments/4060ti/timing.svg)

| Fresh CLI processes | Median | Range across five trials |
|---|---:|---:|
| GPU 0, one clip | 33.015 s | 32.897–33.155 s |
| GPU 1, one clip | 32.933 s | 32.921–33.024 s |
| Sequential, sum per trial | 65.961 s | 65.818–66.088 s |
| Concurrent, both finished | 37.586 s | 37.134–37.931 s |

All 20 clips decoded successfully. For every one of the 10 matching seed and device pairs, FFmpeg produced identical hashes for both decoded video and decoded stereo audio. This checks repeatability within tela. Visual quality and equivalence with ComfyUI remain open questions.

### Where the extra time went

| Per-clip stage, median of 10 | Sequential | Concurrent |
|---|---:|---:|
| Encode | 2.44 s | 4.90 s |
| DiT sampling | 21.25 s | 21.45 s |
| VAE decode | 2.52 s | 2.57 s |

Encoding took roughly twice as long per clip under concurrency. Sampling changed by about 1%. These stage timings exclude some startup and output work. The cause of the encode slowdown has not been isolated.

**Setup** · tela v0.5.26 cu128, FL2VA INT8 ConvRot, Turbo 8, 864×480, 56 frames at 24 fps, generated stereo audio. One Linux Kubernetes Pod with both cards. [Upstream discussion and test offer](https://github.com/sfumato-ai/tela/issues/146#issuecomment-8063760217).

## Platform coverage

| Platform | Evidence | Next question |
|---|---|---|
| RTX 4060 Ti 16 GB ×2 | Measured | How does native multi-GPU scheduling compare when available? |
| DGX Spark GB10 | [Measured](experiments/spark/README.md) | How do quality and latency compare on longer clips and reference inputs? |
| AMD EVO-X2 | Feasibility only | Is a supported AMD execution path available? The [tested build](https://github.com/sfumato-ai/tela/blob/v0.5.26/native/CMakeLists.txt#L24) requires CUDA. |

The [upstream release](https://github.com/sfumato-ai/tela/tree/v0.5.26#getting-started) lists DGX Spark and provides ARM64 source build instructions. The 1.75× result measures throughput across two GPUs running tela. The Spark test measures single-clip latency on one GPU.

Obtain the engine and weights separately. Review the [tela license](https://github.com/sfumato-ai/tela/blob/v0.5.26/LICENSE) and [H3 model terms](https://huggingface.co/MiniMaxAI/MiniMax-H3) before use.
