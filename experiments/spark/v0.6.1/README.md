# Moon Fairy on DGX Spark · tela v0.6.1

[**Play the two clips in Framevote →**](https://framevote.nabe2030.workers.dev/?round=004) · Round 004 · 26 December 2026

[![Two frames from the Moon Fairy dance at 0.50 seconds](moon-004.jpg)](https://framevote.nabe2030.workers.dev/?round=004)

Watch the wink, the fingers forming a heart and the final pose. Switch the sound between A and B at low volume. The player randomizes the order for each new session. You can reveal the engines without voting. The still shows both renders and does not label the player positions.

## What changed from v0.6.0?

The [v0.6.1 release](https://github.com/sfumato-ai/tela/releases/tag/v0.6.1) fixes two specific media paths. H3 two-pass image upscaling preserves the intended 1024-pixel short edge when the sheet size is unspecified. When muxing audio, tela trims overlong PCM to the measured video duration. See [the fixes and tests](https://github.com/sfumato-ai/tela/pull/557). The release also adds [multithreaded tokenization](https://github.com/sfumato-ai/tela/pull/556) and revises [GPU memory accounting, including the unified-memory cap](https://github.com/sfumato-ai/tela/pull/558).

We regenerated **12 landscape clips on DGX Spark. All 12 MP4s matched v0.6.0 byte for byte.** Decoded video and stereo PCM hashes also matched. We used four text-only prompts, each with seeds 43, 45 and 48, at 864 × 480. For the nine 107-frame requests, the median was 47.487 s on v0.6.1 and 47.486 s on archived v0.6.0 runs. The 1 ms difference is below our 250 ms polling interval. We observed no measurable speed change in this set.

Those prompts did not exercise image upscaling or overlong audio. The comparison does not establish lower memory use. The portrait dance below is a separate ComfyUI comparison and falls outside the 12-clip regression test.

## One first request per engine

| Engine | Server startup | Request to completion |
| --- | ---: | ---: |
| ComfyUI 0.46.0 | 4.511 s | 113.767 s |
| [tela 0.6.1](https://github.com/sfumato-ai/tela/releases/tag/v0.6.1) | 6.815 s | 48.239 s |

The tela request finished 65.528 seconds earlier. The ratio was 2.36× for this pair. Each timer started after the server was ready. One run per engine cannot establish typical throughput, a quality winner or an improvement over v0.6.0.

We ran MiniMax H3 on one DGX Spark in a Kubernetes GPU Pod. Both runs used the same text prompt for an original adult Moon Fairy dancer, seed 45, 480 × 864, 107 frames at 24 fps and stereo 32 kHz audio. An identical seed does not guarantee identical movement. We removed identifying metadata and checked decoded video and audio hashes against each original. The player retains the original levels, so loudness may influence preferences.

[Share the dance comparison](https://framevote.nabe2030.workers.dev/?round=004) · [Earlier 0.5.26 benchmark](../README.md) · [Independent project](../../../README.md)
