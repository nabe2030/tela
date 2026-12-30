# tela v0.6.3 · MiniMax H3 on DGX Spark

[日本語](README.ja.md) · 2026-12-30 · [v0.6.3](https://github.com/sfumato-ai/tela/releases/tag/v0.6.3) · [v0.6.2 → v0.6.3](https://github.com/sfumato-ai/tela/compare/v0.6.2...v0.6.3)

tela v0.6.3 adds live image previews and lets you choose when and where a LoRA applies. **On DGX Spark, all 13 MiniMax H3 MP4s matched v0.6.2 byte for byte. Median request time for nine 107-frame landscape clips was 47.492 s, compared with 47.454 s on v0.6.2. The 38 ms gap is smaller than our 250 ms polling interval.**

The [image API](https://github.com/sfumato-ai/tela/pull/615) sends intermediate results over SSE and cancels rendering when the client disconnects. The [LoRA options](https://github.com/sfumato-ai/tela/pull/616) select a noise interval with `:sigma=` and a set of blocks with `:blocks=`. The [tokenizer](https://github.com/sfumato-ai/tela/pull/620) now shares Seppia code. We verified all eight text and string-map files against the referenced Seppia revision. The release also introduces [MAGI-2 building blocks](https://github.com/sfumato-ai/tela/pull/617) and [isolates the version header](https://github.com/sfumato-ai/tela/pull/622) for build caching.

## Two ways to compare the dance

[**Compare the Moon Fairy dance with ComfyUI · 007**](https://framevote.nabe2030.workers.dev/?round=007&lang=en) · [Check the version pair · 008](https://framevote.nabe2030.workers.dev/?round=008&lang=en)

[![Moon Fairy · Framevote 007](moon-007.jpg)](https://framevote.nabe2030.workers.dev/?round=007&lang=en)

Round 007 pairs each new clip with an archived ComfyUI 0.46.0 render. All 13 pairs differ in both video and audio. Try switching the sound at low volume and watch the hands during the turn and the timing of the final pose. Each session randomizes the sides. Voting is optional. Round 008 is an identical-output control. Reveal the labels to see the decoded stream checks.

## Median request time in seconds

| Scene | n | v0.6.2 | v0.6.3 | ComfyUI 0.46.0 |
|---|---:|---:|---:|---:|
| Rain | 3 | 22.357 | 22.605 | 52.432 |
| Clap | 3 | 47.447 | 47.440 | 101.657 |
| Japanese | 3 | 47.684 | 47.979 | 102.792 |
| Bicycle | 3 | 47.438 | 47.469 | 102.413 |
| Landscape 107 | 9 | 47.454 | 47.492 | 102.413 |
| Dance | 1 | 48.450 | 48.530 | 113.767 |

[Individual timings and stream checks](timings.csv)

Request time runs from submission to observed completion, excluding startup and download. We polled every 250 ms. The nine long landscape requests include six first and three warm requests per version. The archived ComfyUI runs had three first and six warm requests. Each input ran once. The warm medians were 47.236 s and 47.437 s respectively for the two tela versions. We cannot establish a speed gain. The previous and new server startup medians across nine starts were 9.549 and 10.546 s.

## How we tested

We built both tags from source for GB10 and ran them serially on one DGX Spark. The FL2VA Turbo 8 setup used INT8 DiT, NVFP4A8 text, INT8 video decoder, Euler, CFG 1 and a fixed folded LoRA. Each version ran seed 45 first for all five prompts. Each landscape prompt then used a fresh server for 43 followed by 48 on the same server. The hottest sensor reached 90 °C. We waited at least 60 seconds after the last reading at or above 85 °C before the next request. Rain has 56 frames. The other clips have 107. Landscape is 864×480 and the single fresh-server dance is 480×864. All clips use 24 fps and 32 kHz stereo audio.

Peak sampled cgroup usage was 74.68 and 75.74 GiB including file cache. Anonymous memory reached 18.37 and 18.40 GiB. These are 250 ms samples on a unified-memory system. They cannot isolate GPU allocations. We verified automated playback with audio for all 26 files and compared SHA-256 for MP4, decoded YUV420p and float32 PCM. Audio and video started together and durations differed by less than 10 ms. This does not establish perceived sync or preference.

Five CPU and three GPU tests passed with no skips. They cover image streaming and disconnect fixtures, LoRA masks and sigma gating, tokenizer behavior and MAGI-2 primitives. The H3 runs use the video API. They do not measure image streaming on real weights, selective LoRA quality or full MAGI-2 generation.
