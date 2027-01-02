# MiniMax H3 benchmarks on AMD Ryzen AI, DGX Spark and dual RTX 4060 Ti and 3060 systems

> **Unofficial project by nabe2030.** This repository is independent of Sfumato AI and has no official endorsement. [Official tela source and releases → sfumato-ai/tela](https://github.com/sfumato-ai/tela)

[日本語](README.ja.md) · [DGX Spark results](experiments/spark/README.md) · [RTX 4060 Ti setup](experiments/4060ti/README.md) · [Measurements](experiments/4060ti/results.jsonl) · [Next experiments](PLAN.md)

**2 Jan 2027 · [Two RTX 3060s at 1344×768](experiments/3060/README.md#v064-dual)** · With tela v0.6.4, two clips took 219.28 s on one card and 113.98 s on two (1.92× throughput). Decoded video and audio matched for both seeds. [Chart](experiments/3060/v064-dual.png) · [CSV](experiments/3060/v064-dual.csv)

**2 Jan 2027 · [tela v0.6.4 on DGX Spark](experiments/spark/v0.6.4/README.md)** · All 13 MiniMax H3 clips differed from v0.6.3 after video decoding. Every audio sample matched. Median request time for nine long landscape clips went from 47.492 s to 47.222 s. [See the scene comparisons, timings and one failed cancellation test](experiments/spark/v0.6.4/README.md).

**29 Dec 2026 · [Radeon 8060S renders MiniMax H3 9.93× faster after tela-rocm PR #11](experiments/ryzen-ai/pr11/README.md)** · Warm median fell from 1,000.33 s to 100.74 s. All ten MP4s matched byte for byte.

## What changed in tela v0.6.3 on DGX Spark?

tela v0.6.3 adds live image previews and lets you choose when and where a LoRA applies. On DGX Spark, all 13 MiniMax H3 MP4s matched v0.6.2 byte for byte. Median request time for nine 107-frame landscape clips was 47.492 s, compared with 47.454 s on v0.6.2. The 38 ms gap is smaller than our 250 ms polling interval.

[**Compare the Moon Fairy dance with ComfyUI · 007**](https://framevote.nabe2030.workers.dev/?round=007&lang=en) · [Check the version pair · 008](https://framevote.nabe2030.workers.dev/?round=008&lang=en) · [Tests and timings](experiments/spark/v0.6.3/README.md)

[![Framevote 007 · Moon Fairy](experiments/spark/v0.6.3/moon-007.jpg)](https://framevote.nabe2030.workers.dev/?round=007&lang=en)

## Browse by hardware

**28 Dec 2026 · [RTX 3060 follow-up](experiments/3060/vram/README.md#dit-reload)** — A separate trace measured a 14.509 s median DiT reload on the next request, close to the 14.495 s warm latency gap in the official build. [Upstream discussion](https://github.com/sfumato-ai/tela/issues/574#issuecomment-8138023563)

| Research repository | Hardware | What you can compare |
|---|---|---|
| [DGX Spark](https://github.com/nabe2030/tela-dgx-spark) | NVIDIA GB10 | Single-clip latency, ComfyUI and output consistency across releases |
| [EVO-X2](https://github.com/nabe2030/tela-evo-x2) | Ryzen AI Max+ 395 · Radeon 8060S | HIP and Vulkan on Linux, D128 attention optimizations |
| [Dual RTX systems](https://github.com/nabe2030/tela-multi-rtx) | 2 × RTX 4060 Ti 16 GB or 2 × RTX 3060 12 GB | Two concurrent clips, single-card VRAM budgets and caching |

Each repository links to the methods and raw measurements. Check what the timer covers before comparing systems. A warm server request, a fresh process and a pair of concurrent jobs measure different things.

**Development fork** · [tela-vulkan](https://github.com/nabe2030/tela-vulkan) carries changes proposed for ajwahab’s Vulkan branch. [D128 shader PR](https://github.com/ajwahab/tela/pull/1) · [Earlier patch measurements](experiments/ryzen-ai/optimization/README.md)

**Watch the clips** · [ComfyUI vs tela on DGX Spark](https://framevote.nabe2030.workers.dev/?round=004&lang=en) · [13 RTX 3060 and DGX Spark pairs](https://framevote.nabe2030.workers.dev/?round=006&lang=en)

<details>
<summary>Expand the original benchmark summaries and methods</summary>

## RTX 3060 12 GB · Two independent 864×480 clips in 64.77 seconds

[Two cards running separate CLI processes](experiments/3060/README.md) finished the pair in 64.772 s versus 119.636 s sequentially (1.85× throughput). A later rerun took 76.760 s versus 134.784 s. On [one card running a server](experiments/3060/vram/README.md), a 10 GiB budget cut warm latency from 59.682 to 45.175 s. Caching the repeated prompt brought it to 42.572 s.

[Compare 13 RTX 3060 and DGX Spark pairs in Framevote 006](https://framevote.nabe2030.workers.dev/?round=006&lang=en). These separate standard renders also differ in text encoder precision.

## Radeon 8060S · 99.47 s with HIP and 186.22 s with Vulkan

Across three seeds, mean time to save 56 frames with sound fell by 3.83% on HIP with cached packed weights and 20.39% on Vulkan. All six before/after MP4 pairs matched byte for byte.

[Paired results](experiments/ryzen-ai/optimization/README.md) · [Patches and build notes](experiments/ryzen-ai/optimization/BUILD.md) · [CSV](experiments/ryzen-ai/optimization/runs.csv)

## AMD Ryzen AI Max+ 395 · identical video and audio on two tela-rocm releases

On Linux with the integrated Radeon 8060S, our **v0.6.1-rocm.1 port took 110.68 s with an empty weight cache and 110.38 s and 103.13 s on reuse**. The previous port took 108.12 s on its first run. Our earlier ComfyUI ROCm run took 215.51 s on the same machine. Times include startup and saving 56 frames with sound.

[What changed on gfx1151](experiments/ryzen-ai/README.md) · [Measurements](experiments/ryzen-ai/results.csv)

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
| RTX 3060 12 GB ×2 | [Measured](experiments/3060/README.md) | Does the 10 GiB gain hold for longer clips? |
| RTX 4060 Ti 16 GB ×2 | Measured | How does native multi-GPU scheduling compare when available? |
| DGX Spark GB10 | [Measured](experiments/spark/README.md) | How do quality and latency compare on longer clips and reference inputs? |
| AMD EVO-X2 | [Local HIP and Vulkan builds measured](experiments/ryzen-ai/README.md) | Does the gain persist across seeds and longer clips? |

The [upstream release](https://github.com/sfumato-ai/tela/tree/v0.5.26#getting-started) lists DGX Spark and provides ARM64 source build instructions. The 1.75× result measures throughput across two GPUs running tela. The Spark test measures single-clip latency on one GPU.

Obtain the engine and weights separately. Review the [tela license](https://github.com/sfumato-ai/tela/blob/v0.5.26/LICENSE) and [H3 model terms](https://huggingface.co/MiniMaxAI/MiniMax-H3) before use.

</details>

## License

Original benchmark reports, measurements and scripts in this repository are available under the [Apache License 2.0](LICENSE) unless otherwise marked. Third-party materials retain their own terms. The [gfx1151](experiments/ryzen-ai/gfx1151/LICENSE) and [optimization](experiments/ryzen-ai/optimization/LICENSE) directories carry separate Business Source License 1.1 terms. The root license does not cover the upstream tela engine or model weights.
