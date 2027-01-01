# tela v0.6.4 on DGX Spark — all 13 H3 videos changed, all 13 audio tracks matched

2 January 2027 · [Release notes](https://github.com/sfumato-ai/tela/releases/tag/v0.6.4) · [Changes since v0.6.3](https://github.com/sfumato-ai/tela/compare/v0.6.3...v0.6.4) · [Per-clip measurements](timings.csv)

tela v0.6.4 adds [MAGI-2 video generation](https://github.com/sfumato-ai/tela/pull/630) and [animated sampling previews](https://github.com/sfumato-ai/tela/pull/723). For people already using MiniMax H3, the practical question is whether a saved prompt and seed still reproduce the same clip.

In our [previous comparison](../v0.6.3/README.md), all 13 MP4 files matched across two releases. This time, **every v0.6.4 clip differed from v0.6.3 after video decoding**. The decoded audio matched sample for sample in all 13 pairs. If you need to reproduce an existing shot exactly, keep the original render and record the engine version alongside the seed.

## Where the images changed most

Bicycle stood out. Its three seeds produced the three lowest structural similarity scores in the set. SSIM measures how closely images match, with 1 indicating identical images. It cannot tell us which version looks better.

| Scene | Pairs | Median SSIM | v0.6.3 median request | v0.6.4 median request |
|---|---:|---:|---:|---:|
| Rain | 3 | 0.991335 | 22.605 s | 22.341 s |
| Clap | 3 | 0.993410 | 47.440 s | 46.969 s |
| Japanese speech | 3 | 0.993031 | 47.979 s | 47.264 s |
| Bicycle | 3 | 0.984288 | 47.469 s | 47.195 s |
| White Moon Fairy | 1 | 0.989106 | 48.530 s | 48.276 s |

Across all 13 pairs, median SSIM was 0.992230. We compared SHA-256 hashes of the MP4 files, decoded YUV420p video and decoded float32 PCM audio separately. That rules out container metadata as the sole explanation for the differences. In a separate comparison with archived ComfyUI 0.46.0 outputs, both video and audio differed in all 13 pairs.

## How much did the timing change?

Every request finished sooner in the new run. For the nine 107-frame landscape clips, the median fell from **47.492 s to 47.222 s**. The 270 ms gap is close to our 250 ms polling interval. We measured each input once per version and used archived v0.6.3 timings, so the data cannot establish a repeatable speedup.

| Measurement | Samples per version | v0.6.3 | v0.6.4 |
|---|---:|---:|---:|
| Server startup | 9 | 10.546 s | 8.553 s |
| First request, 107-frame landscape | 6 | 47.592 s | 47.224 s |
| Warm request, 107-frame landscape | 3 | 47.437 s | 46.969 s |

The table reports medians. Request time ran from submission until the client observed completion, excluding startup and download. In the [CSV](timings.csv), two seeds sharing a server also share its startup time. Count only rows marked `first` when computing the startup median.

## One cancellation test failed

All 13 standard renders completed. Separately, **10 of 11 upstream tests passed**, with no skips. The [H3 streaming decode test](https://github.com/sfumato-ai/tela/blob/v0.6.4/native/tests/l0/h3_streaming_decode_invariants.cpp#L246-L264) cancelled a synthetic decode and checked that no partial file remained. Both checks passed. The test then required the device to report exactly the same number of free bytes before and after cancellation.

A diagnostic rerun reproduced the failure after 17 frames. The process usage reading stayed at 182,960,128 bytes while device-wide free memory fell by 14,045,184 bytes (13.4 MiB). On a unified-memory system, that difference alone cannot establish a leak. The [same assertion existed in v0.6.3](https://github.com/sfumato-ai/tela/blob/v0.6.3/native/tests/l0/h3_streaming_decode_invariants.cpp), but our earlier run did not include this test. Whether the failure is new remains open.

To reproduce with a test-enabled build, run the following command from the source checkout.

```sh
ctest --test-dir build -R '^h3_streaming_decode_invariants$' --output-on-failure
```

## What the comparison covers

We built tela from source for DGX Spark GB10 on Linux ARM64. The H3 FL2VA Turbo setup used eight Euler steps, CFG 1, a fixed folded LoRA, INT8 DiT, NVFP4A8 text encoding and INT8 video decoding. We kept previews off. Each scene started with seed 45 on a fresh server. Each landscape scene then used another server for seed 43 followed by seed 48. Rain used 56 frames and the other scenes used 107. Landscape clips were 864×480 and the dance was 480×864, all at 24 fps with 32 kHz stereo audio.

The release [restores H3 behavior for short runs with step caching and implicit audio input](https://github.com/sfumato-ai/tela/pull/679), [rejects non-finite guidance and schedule values](https://github.com/sfumato-ai/tela/pull/698) and [reserves memory for TAEH3 previews](https://github.com/sfumato-ai/tela/pull/726). We did not isolate which change affected the video. The tests used preview fixtures. We did not run real TAEH3 weights on an 8 GiB GPU, benchmark MAGI-2 or assess viewer preference.
