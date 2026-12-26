# MiniMax H3 on two RTX 3060 12 GB cards

[日本語](README.ja.md) · [Single-card VRAM test](vram/README.md) · [Summary](../../README.md) · [Measurements and decoded hashes](results.jsonl) · [Earlier RTX 4060 Ti protocol](../4060ti/README.md)

Two independent clips took **64.772 s together** and **119.636 s sequentially**. That gives 1.85× throughput on this system. Each CLI used one GPU. The 4060 Ti system remained faster in absolute time.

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

## Compare the RTX 3060 with DGX Spark

[![Moon Fairy dance on both systems](moon-006.jpg)](https://framevote.nabe2030.workers.dev/?round=006&lang=en)

[Play 13 pairs in Framevote 006](https://framevote.nabe2030.workers.dev/?round=006&lang=en). Voting is optional. The portrait dance comes first, followed by three seeds each for rain, clapping, Japanese speech and cycling.

These clips come from a separate tela v0.6.1 run on a single 3060 with automatic VRAM and caching off. Both systems used matching prompts, seeds, dimensions, frame counts, 24 fps, FL2VA INT8 and Turbo 8. The text encoder used INT8 on the 3060 and NVFP4A8 on Spark. Differences can reflect both hardware and text precision.
