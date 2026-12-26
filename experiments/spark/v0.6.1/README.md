# Moon Fairy on DGX Spark · tela v0.6.1

[**Play the two clips in Framevote →**](https://framevote.nabe2030.workers.dev/?round=004) · Round 004 · 26 December 2026

[![Two frames from the Moon Fairy dance at 0.50 seconds](moon-004.jpg)](https://framevote.nabe2030.workers.dev/?round=004)

Watch the wink, the fingers forming a heart and the final pose. Switch the sound between A and B at low volume. The player randomizes the order for each new session. You can reveal the engines without voting. The still shows both renders and does not label the player positions.

## One first request per engine

| Engine | Server startup | Request to completion |
| --- | ---: | ---: |
| ComfyUI 0.46.0 | 4.511 s | 113.767 s |
| [tela 0.6.1](https://github.com/sfumato-ai/tela/releases/tag/v0.6.1) | 6.815 s | 48.239 s |

The tela request finished 65.528 seconds earlier. The ratio was 2.36× for this pair. Each timer started after the server was ready. One run per engine cannot establish typical throughput, a quality winner or an improvement over v0.6.0.

We ran MiniMax H3 on one DGX Spark in a Kubernetes GPU Pod. Both runs used the same text prompt for an original adult Moon Fairy dancer, seed 45, 480 × 864, 107 frames at 24 fps and stereo 32 kHz audio. An identical seed does not guarantee identical movement. We removed identifying metadata and checked decoded video and audio hashes against each original. The player retains the original levels, so loudness may influence preferences.

[Share the dance comparison](https://framevote.nabe2030.workers.dev/?round=004) · [Earlier 0.5.26 benchmark](../README.md) · [Independent project](../../../README.md)
