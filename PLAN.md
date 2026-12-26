# Can tela run the same MiniMax H3 jobs as ComfyUI?

[Results](README.md) · [First workload](experiments/4060ti/README.md)

## DGX Spark · first timing comparison complete

[Method and results](experiments/spark/README.md) · [Per-request data](experiments/spark/results.csv)

1. Retain paired outputs for human review of motion, speech, audio levels, sync and prompt adherence. Test longer clips and more prompts.
2. Measure first-frame guidance, first/last frames and Ref2VA with image, video and audio references. Track unsupported cases and repeated-request stability.
3. Randomize engine order across more runs and collect comparable stage timings and unified memory measurements. Avoid counting shared allocations twice.

## AMD EVO-X2 · repeat the comparison across workloads

[Local HIP and Vulkan builds](experiments/ryzen-ai/README.md) completed H3 on the Radeon 8060S. Next, randomize run order across seeds, compare longer clips and collect matched stage timings. Keep the community forks separate from official CUDA releases.

## Multiple NVIDIA GPUs · future work

Follow [upstream issue 146](https://github.com/sfumato-ai/tela/issues/146). Keep independent-job throughput, worker-pool throughput and single-clip latency in separate tables.

[ComfyUI-Tela-H3-2GPU-Rollback](https://github.com/KKLT26/ComfyUI-Tela-H3-2GPU-Rollback) describes a separate two-GPU implementation. We have not tested it. The published baseline used the upstream release.
