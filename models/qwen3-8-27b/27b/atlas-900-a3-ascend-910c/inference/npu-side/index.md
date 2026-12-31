# Concepts

* [Qwen3.8-27B 开 VLLM_USE_BREAKABLE_CUDAGRAPH 致 GDN 回退同步卡死捕获 EE1016，禁用该 env 用普通 FULL_AND_PIECEWISE](breakable-cudagraph-ee1016-avoid.md)
* [Qwen3.8-27B 64 层 FULL_AND_PIECEWISE 多档捕获撞流上限 EE1023，捕获档位降到 4 档启动](ee1023-cudagraph-capture-sizes-cap.md)
* [Qwen3.8-27B v0.34.0rc1-a3 上显式 cudagraph_capture_sizes 导致 serve 启动 ERR99999](explicit-capture-sizes-err99999.md)
* [单容器多 rank HCCL 初始化抢 60000 端口（EI0019/EI0015），用 lo 别名与每 rank HCCL_IF_IP 规避](hccl-multirank-single-container-port.md)
* [Qwen3.8-27B MM+ReduceScatter prefill 融合仅降 TTFT 0.7~1.0%，decode 融合 TPOT 恶化 573%](mmrs-prefill-fusion.md)
* [Qwen3.8-27B MTP 的 cudagraph_capture_sizes 必须按 B×(1+K) 且不超过 max](mtp-capture-sizes-multiple-of-b-times-1-plus-k.md)
* [Qwen3.8-27B 启用 MTP 时 gpu-memory-utilization 0.80/0.90 会 OOM，降到 0.70 启动](mtp-gpu-memory-fraction-070.md)
* [Qwen3.8-27B 910C 上 npu_mm_all_reduce_base 在 CANN 9.2.1 三种 comm_mode 下均不可用](npu-mm-all-reduce-base-unavailable.md)
* [Qwen3.8-27B DFlash/DSpine 启动时 prefix-match-unit 16 被 DFlashSlidingWindowManager 拒绝](prefix-match-unit-16-dflash-rejected.md)
* [Qwen3.8-27B 长上下文单并发 bf16→W8A8(ascend) 量化，E2E -27.6~27.9% 且 KV 余量增大](w8a8-longctx-single-concurrency.md)
