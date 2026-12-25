# Can tela run the same MiniMax H3 jobs as ComfyUI?

[Results](README.md) · [First workload](experiments/4060ti/README.md)

## DGX Spark · first timing comparison complete

[Method and results](experiments/spark/README.md) · [Per-request data](experiments/spark/results.csv)

1. Retain paired outputs for human review of motion, speech, audio levels, sync and prompt adherence. Test longer clips and more prompts.
2. Measure first-frame guidance, first/last frames and Ref2VA with image, video and audio references. Track unsupported cases and repeated-request stability.
3. Randomize engine order across more runs and collect comparable stage timings and unified memory measurements. Avoid counting shared allocations twice.

## AMD EVO-X2 · feasibility only

Check for an upstream-supported backend and compatible kernels before any performance test. The measured tela release targets NVIDIA CUDA. If an alternative H3 runtime is tested, report it under its own name and record differences in precision and features.

One candidate for review is [jaseyou/tela-rocm](https://github.com/jaseyou/tela-rocm), a community HIP port. We have not established EVO-X2 compatibility. Any results for that port will be labeled separately.

## Multiple NVIDIA GPUs · future work

Follow [upstream issue 146](https://github.com/sfumato-ai/tela/issues/146). Keep independent-job throughput, worker-pool throughput and single-clip latency in separate tables.

[ComfyUI-Tela-H3-2GPU-Rollback](https://github.com/KKLT26/ComfyUI-Tela-H3-2GPU-Rollback) describes a separate two-GPU implementation. We have not tested it. The published baseline used the upstream release.
