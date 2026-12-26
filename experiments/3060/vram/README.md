# Why did a 10 GiB budget help a 12 GB RTX 3060?

[日本語](README.ja.md) · [40 requests and decoded hashes](measurements.csv) · [Two-card throughput](../README.md)

On one RTX 3060, lowering the VRAM budget from automatic to 10 GiB **cut median warm latency from 59.682 to 45.175 seconds** with prompt caching off. That is a 24.3% reduction. Reusing an identical prompt with caching on brought the median to **42.572 seconds**, 28.7% below the uncached automatic setting. The matching video and audio hashes cover four specific seeds in this server test.

## The first request hides the difference

Each row starts a fresh [tela v0.6.1](https://github.com/sfumato-ai/tela/releases/tag/v0.6.1) cu128 server. Startup ends at readiness. The next four times measure request submission through completion, before fetching or checking the file. Times are seconds.

| VRAM budget | Encode cache | Startup | First, 43 | Warm, 45 | 48 | 50 | Warm median | Peak MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Auto | Off | 27.007 | 45.595 | 60.483 | 59.680 | 59.682 | **59.682** | 11,373 |
| Auto | On | 35.489 | 45.391 | 57.876 | 57.476 | 57.481 | **57.481** | 11,373 |
| 10 GiB | Off | 35.742 | 44.990 | 44.979 | 45.181 | 45.175 | **45.175** | 9,895 |
| 10 GiB | On | 38.788 | 45.396 | 42.572 | 42.570 | 42.763 | **42.572** | 9,895 |
| Auto repeat | Off | 34.490 | 45.579 | 55.642 | 59.674 | 59.675 | **59.674** | 11,373 |

The automatic setting kept 27 of 50 DiT blocks resident. With a 10 GiB budget it kept 23. Sampling still took about 38 s. On the uncached automatic run, the three warm requests logged `decode_evict` and 15.4–16.3 s in the engine's “other” category. At 10 GiB, that category fell below one second. The logs suggest a memory-management cost. They do not prove which operation took that time.

The first requests all took about 45 s. Startup varied, so the fastest warm setting may take longer for a one-off clip. Both cache-enabled runs recorded three warm hits. The 10 GiB uncached result is useful when prompts change, though this test held the text fixed.

## Reproduce the comparison

Linux x86-64, driver 580.178.04, sm_86, PCIe Gen4 x16. One server used GPU 0 in a Pod with a 52 GiB RAM limit. File cache reached the limit with no OOM. The 10 GiB arms sampled up to 41.05 GiB of anonymous memory. Use the [same five model files](../../4060ti/README.md) and a separate work directory per arm.

```sh
tela serve --listen 127.0.0.1:8765 --offline --device 0 \
  --models /models --work-dir /tmp/h3-ten-cached \
  --checkpoint minimax_h3_fl2va_pruned_int8_convrot.safetensors \
  --quant dit=int8 --quant text=int8 --spark off \
  --lora none --lora minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors:1.0 \
  --sampler euler --cfg 1.0 --shift 6/3 \
  --knots 1.0,0.976744,0.947368,0.909091,0.857143,0.782609,0.666667,0.461538,0.0 \
  --vram-budget 10gib --encode-cache on
```

Omit `--vram-budget` for auto. Set `--encode-cache off` for the uncached arms. After readiness, POST this body to `/v1/videos` with seeds 43, 45, 48 and 50 in order. Poll the returned ID every 200 ms. Use a fresh cache directory per arm.

```json
{"prompt":"A red ceramic mug on a wooden table beside a window. A slow camera push in. Leaves move outside. Gentle rain sounds.","size":"864x480","frames":56,"seed":43,"audio":"generate","preview":false}
```

Compare decoded streams with FFmpeg 5.1.9 using `ffmpeg -v error -xerror -i clip.mp4 -map 0:v -map 0:a -f streamhash -hash sha256 -`. Hash equality here is within the server comparison. The independent CLI experiment uses a different execution path.

## Other observations

- v0.5.26 auto took 45.776 s uncached and 43.366 s cached. The earlier cached server matched three of four v0.6.1 auto outputs. These fixed-order runs do not establish a regression across hosts.
- On v0.6.1, [INT4](https://huggingface.co/sfumato-ai/MiniMax-H3-INT4/tree/8d84e5ea06fcb341efb78478c2f5a947452f34d9) with branch LoRA kept 42 blocks resident. DiT-only INT4 took 55.417 s. Quantizing text too took 54.418 s and reduced startup to 11.920 s. Both changed all four outputs. No quality ranking follows from those differences.
- The other card, PCIe Gen4 x4, took 61.686 s on auto. Card and slot changed together. The CSV follows run order with one first request and three warm requests per arm.

[Compare RTX 3060 and DGX Spark in Framevote 006](https://framevote.nabe2030.workers.dev/?round=006&lang=en). Those 13 pairs use a separate standard run with automatic VRAM and cache off. They compare two systems with different text precision.
