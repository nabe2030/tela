# Independent benchmarks for tela

> **Unofficial project by nabe2030.** This repository is independent of Sfumato AI and has no official endorsement. [Official tela source and releases → sfumato-ai/tela](https://github.com/sfumato-ai/tela)

[日本語](README.ja.md) · [Reproduce the test](experiments/4060ti/README.md) · [Measurements](experiments/4060ti/results.jsonl) · [Next experiments](PLAN.md)

Can tela take over inference in an existing ComfyUI video pipeline while keeping the same MiniMax H3 models, inputs and output requirements? We are testing that question across hardware configurations.

## First results · 25 December 2026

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
| DGX Spark GB10 | Planned | On the same GPU, can tela replace ComfyUI for a matched H3 task? |
| AMD EVO-X2 | Feasibility only | Is a supported AMD execution path available? The [tested build](https://github.com/sfumato-ai/tela/blob/v0.5.26/native/CMakeLists.txt#L24) requires CUDA. |

No cross-platform speedup is claimed. The repository contains benchmark code and numerical results only. Obtain tela and the model files separately under their respective licenses.
