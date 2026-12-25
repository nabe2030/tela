# Can tela run the same MiniMax H3 jobs as ComfyUI?

[Results](README.md) · [First workload](experiments/4060ti/README.md)

## DGX Spark · planned

Run both engines in isolated GPU Pods on the same GB10, one at a time. First check ARM64 build support, available storage and model hashes. Preserve the existing workflow. Publish the exact ComfyUI graph settings and matching tela arguments after validating the comparison.

1. Use the same text-only FL2VA case as the [4060 Ti test](experiments/4060ti/bench.py). Match checkpoint hashes, LoRA, prompt, seed list, encoder precision, VAE, sampling schedule, dense attention, generated audio, dimensions and actual frame count. Identify any unavoidable differences.
2. Time a fresh process separately from resident runs. Measure from request acceptance through playable output for both engines. Report setup, encode, sampling, decode, file writing and total time where available. Separate queue and transfer overhead. Alternate engine order across five paired trials and document cache policy.
3. Report unified memory usage without adding overlapping GPU and system counters. Check decode success, duration, audio sync, motion, visual artifacts and prompt adherence. Matching seeds across engines need not produce identical noise.
4. Expand to first-frame guidance, first/last frames and Ref2VA with image, video and audio references. Record unsupported cases, failed jobs, repeated-request stability and cleanup. Decide by workflow, including quality and reliability alongside latency.

## AMD EVO-X2 · feasibility only

Check for an upstream-supported backend and compatible kernels before any performance test. The measured tela release targets NVIDIA CUDA. If an alternative H3 runtime is tested, report it under its own name and record differences in precision and features.

One candidate for review is [jaseyou/tela-rocm](https://github.com/jaseyou/tela-rocm), a community HIP port. We have not established EVO-X2 compatibility. Any results for that port will be labeled separately.

## Multiple NVIDIA GPUs · future work

Follow [upstream issue 146](https://github.com/sfumato-ai/tela/issues/146). Keep independent-job throughput, worker-pool throughput and single-clip latency in separate tables.

[ComfyUI-Tela-H3-2GPU-Rollback](https://github.com/KKLT26/ComfyUI-Tela-H3-2GPU-Rollback) describes a separate two-GPU implementation. We have not tested it. The published baseline used the upstream release.
