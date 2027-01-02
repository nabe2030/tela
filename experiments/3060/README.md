# MiniMax H3 on two RTX 3060 12 GB cards

[日本語](README.ja.md) · [Single-card VRAM test](vram/README.md) · [Summary](../../README.md) · [Measurements and decoded hashes](results.jsonl) · [Earlier RTX 4060 Ti protocol](../4060ti/README.md) · [1344×768 follow-up](#v064-dual)

In the original v0.5.26 test at 864×480, two independent clips took **64.772 s together** and **119.636 s sequentially**. That gives 1.85× throughput on this system. Each CLI used one GPU. The 4060 Ti system remained faster in absolute time.

![Two clips rendered sequentially and concurrently on two RTX 3060 cards](timing.png)

| Five trials, seconds | Median | Range |
|---|---:|---:|
| GPU 0 alone | 60.764 | 53.036–61.914 |
| GPU 1 alone | 58.864 | 58.781–61.128 |
| Sequential sum per trial | 119.636 | 114.164–120.778 |
| Parallel time to finish both | 64.772 | 61.715–65.341 |

## What changed with 12 GB per card?

The first render kept 27 of 50 DiT blocks on the GPU and streamed 23. The [4060 Ti test](../4060ti/README.md) kept 38 resident. Observed peak memory was 11,413 MiB on each 3060. The cards ran at PCIe Gen4 x16 and x4 under load. The systems also differed in driver, available RAM and links, so this comparison cannot isolate the effect of VRAM or bandwidth.

Median per-clip encoding took 6.32 s sequentially and 7.30 s concurrently. Sampling took 37.87 and 38.15 s. These stage medians exclude startup and need not add up to the wall time.

## Method

Linux, driver 580.178.04, tela v0.5.26 cu128, FFmpeg 5.1.9. Both GPUs passed doctor. The [same weights, prompt and CLI settings](../4060ti/bench.py) used FL2VA INT8 ConvRot, Qwen3-VL INT8 and Turbo 8 at 864×480, 56 frames, 24 fps with stereo audio. Each trial ran two fresh CLI processes sequentially, then concurrently with the same seeds on the same devices. GPU 0 took even seeds 42–50 and GPU 1 the next odd seeds. Timing includes startup and writing. Polls were 350 ms apart plus monitoring overhead. OS file cache was available.

The Pod requested 40 GiB and had a 52 GiB limit. Memory including file cache reached that limit. Peak sampled anonymous memory was 25.47 GiB. There were no OOM events. An initial guard paused before the first parallel trial. After inspecting shared file cache, we retained the serial results and monitored available RAM and non-file memory during the remaining trials. The timing method stayed the same.

All 20 clips decoded. FFmpeg SHA-256 stream hashes matched for video and audio in all ten same-seed comparisons **within the 3060 system**. Validation ran outside timing. We did not compare decoded output across GPU models, assess perceived quality or split a single clip across devices.

From the repository root, run `python experiments/4060ti/summary.py experiments/3060/results.jsonl` to recompute the medians.

## Rerendering the same seeds

The temporary files from the first test were lost when the Pod was removed. We [rendered all 20 clips again](rerun.csv). Each decoded video and audio hash matched its original record. The second run took 134.784 s sequentially and 76.760 s concurrently at the median. The chart above uses the first run only.

<a id="v064-dual"></a>

## 2 January 2027 · Two 1344×768 clips in 114 seconds

With tela v0.6.4, one RTX 3060 12 GB finished two clips in **219.28 seconds**. Running one independent CLI process on each of two cards cut that to **113.98 seconds**. The pair took 105.30 seconds less (48.0%), giving **1.92× throughput**.

![One GPU runs seeds 404 and 405 in sequence for 219.28 seconds. On separate GPUs they overlap and finish in 113.98 seconds.](v064-dual.png)

| Mode | Seed 404 | Seed 405 | Both complete |
|---|---:|---:|---:|
| Sequential on GPU 0 | 109.13 s | 110.15 s | 219.28 s |
| Concurrent on GPUs 0 and 1 | 113.98 s | 112.08 s | 113.98 s |

Each individual render took a little longer when the two ran together. The benefit comes from trying two seeds at once. For both seeds, the SHA-256 hashes of decoded video and PCM audio matched between modes. The [four runs in CSV](v064-dual.csv) include the timings and both stream hashes.

### How did the x4 card perform?

| Concurrent run | GPU 0 · seed 404 | GPU 1 · seed 405 |
|---|---:|---:|
| PCIe Gen4 link under load | x16 | x4 |
| DiT | 60.44 s | 57.95 s |
| FP16 VAE decode | 31.36 s | 30.30 s |
| Peak VRAM | 10.92 GiB | 10.92 GiB |
| Highest sampled temperature | 83 °C | 68 °C |

The x4 card finished within two seconds of the x16 card. The cards ran different seeds in a single pair, so this does not isolate the effect of PCIe bandwidth.

### Host memory

| Sampled metric | GPU 0 alone, seed 404 | Both GPUs |
|---|---:|---:|
| Peak container anonymous + kernel memory | 17.89 GiB | 35.57 GiB |
| Minimum host memory available | 41.24 GiB | 23.80 GiB |

Linux reported 62 GiB of RAM. The container reached its 52 GiB limit with file cache included. Neither run recorded an out-of-memory event. A 32 GB host would need a separate test.

### Conditions and comparison with the earlier test

We used Linux, driver 580.196.07, CUDA 12.8, H3 FL2VA INT8 ConvRot, Qwen3-VL INT8, Turbo v4 EMA fold 1.0, Euler with four steps, CFG 1, shift 12/3, Spark on, preview off, FP16 video VAE and FP32 audio VAE. Each run used the same first frame and prompt. We requested 48 frames and verified 56 output frames at 24 fps with stereo audio.

Every clip started in a fresh CLI process and missed the prompt cache. OS file caching was uncontrolled. Times include startup and writing the file. We summed the two sequential runs and timed the concurrent pair from launch until both processes exited.

| Test | Resolution | Steps | Sequential | Concurrent | Throughput |
|---|---|---:|---:|---:|---:|
| v0.5.26 · median of five pairs | 864×480 | 8 | 119.64 s | 64.77 s | 1.85× |
| v0.6.4 · one pair | 1344×768 | 4 | 219.28 s | 113.98 s | 1.92× |

The earlier sequential test used each card in turn. This time both sequential clips ran on GPU 0. The workload, baseline and sample size changed, so the ratios cannot establish a speedup between releases. See [the separate single-GPU FP16 VAE comparison in issue #748](https://github.com/sfumato-ai/tela/issues/748#issuecomment-8299907680).

## Compare the RTX 3060 with DGX Spark

[![Moon Fairy dance on both systems](moon-006.jpg)](https://framevote.nabe2030.workers.dev/?round=006&lang=en)

[Play 13 pairs in Framevote 006](https://framevote.nabe2030.workers.dev/?round=006&lang=en). Voting is optional. The portrait dance comes first, followed by three seeds each for rain, clapping, Japanese speech and cycling.

These clips come from a separate tela v0.6.1 run on a single 3060 with automatic VRAM and caching off. Both systems used matching prompts, seeds, dimensions, frame counts, 24 fps, FL2VA INT8 and Turbo 8. The text encoder used INT8 on the 3060 and NVFP4A8 on Spark. Differences can reflect both hardware and text precision.
