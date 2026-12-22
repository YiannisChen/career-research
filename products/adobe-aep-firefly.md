# Adobe：Experience Platform、Agent Orchestrator 与 Firefly

> **Preliminary Findings**：本页来自第一批研究，样本只有 22 份 JD。其中的优先级、匹配度、个人建议和项目内容暂不作为决策依据。最新市场研究见 [Phase 1B 跨公司总结](../market-trends/phase-1b-cross-company-summary.md)。

调研日期 2026-12-22。性能数字为公司自报。

## Real-Time CDP：中心与边缘

[架构文章，2026-02-06](https://business.adobe.com/blog/inside-the-architecture-of-adobe-real-time-cdp)

- 中心负责数据统一、治理和策略；边缘保存就近的用户 profile，完成毫秒级决策。
- 压测为 100,000 RPS、持续 35 分钟、4,000 万个 profile。预热后 p50 低于 50 ms，p95 低于 70 ms，p99 低于 300 ms。

**取舍**：边缘副本降低延迟，但要处理中心与边缘的数据新鲜度、删除请求传播和热点 profile。[推断，文章未详细披露]

## 数据底座

[Iceberg at Adobe，2020-12-03](https://blog.developer.adobe.com/iceberg-at-adobe-88cf1950e866)：当时每天约 100 万个 batch、13 TB、320 亿事件；Kafka 与 Spark Streaming 写入，Iceberg 用 snapshot 处理并发读写和回滚。

这是六年前的资料，规模和具体组件可能已改变。仍有价值的是问题本身：小文件、并发提交、schema 演进和历史数据重写。

## Agent Orchestrator

[安全架构白皮书，2026-05](https://www.adobe.com/cc-shared/assets/pdf/trust-center/ungated/whitepapers/experience-cloud/adobe-experience-platform-agent-orchestrator-security-overview.pdf)

1. 用户通过 Adobe IMS 登录并检查授权。
2. reasoning engine 检查请求，再确认用户是否有权提出这类问题。
3. LLM 选择 agent，或判断超出范围。
4. agent 查询文档、元数据或字段信息。
5. 输入输出经过内容过滤后返回。

Azure 实例使用 Azure OpenAI，AWS 实例通过 Bedrock 使用 Claude。知识库按 sandbox 隔离。

**观察**：权限检查在选择 agent 之前执行，模型不能自行扩大权限。这比在 prompt 中要求“不要越权”可靠。官方没有公开 evaluation 指标，效果为 Unknown。

## Firefly 推理

[NVIDIA 技术文章，2025-04-21](https://developer.nvidia.com/blog/optimizing-transformer-based-diffusion-models-for-video-generation-with-nvidia-tensorrt/)：Firefly 视频模型通过 TensorRT、FP8/BF16 混合精度和量化，使 diffusion latency 下降 60%，总成本下降近 40%。Profiling 显示 attention 是主要瓶颈。

这类工作要求 GPU 性能背景，适合作为理解方向，不建议列为 2027 年上半年的主线。

## 团队需要的能力

抽取 33 份美国正式工程岗位：20 份提到性能或可靠性，19 份 Python，17 份 agents，16 份 cloud，12 份 Spark，10 份 SQL。样本只覆盖搜索结果可取的部分，且多为 Senior。
