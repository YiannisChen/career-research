# ServiceNow：Agent 平台、运行时与评测

> **Preliminary Findings**：本页来自第一批研究，样本只有 22 份 JD。其中的优先级、匹配度、个人建议和项目内容暂不作为决策依据。最新市场研究见 [Phase 1B 跨公司总结](../market-trends/phase-1b-cross-company-summary.md)。

调研日期 2026-12-22

## 平台基础 [事实]

- 每个客户有独立的应用层和数据库，数据中心成对部署用于冗余。（[FY2025 10-K](https://www.sec.gov/Archives/edgar/data/1373715/000137371526000007/now-20251231.htm)）
- 平台使用统一数据模型，通过 MID Server 和 Workflow Data Fabric 接入外部系统。（[官方文档](https://www.servicenow.com/docs/r/platform-administration/how-now-platform-works.html)）
- RaptorDB Pro 用同一引擎处理事务和分析。官网没有给出可复现的测试条件，性能说法只能视为营销数据。（[产品页](https://www.servicenow.com/au/products/raptordb.html)）

**取舍 [推断]**：独立实例方便隔离、合规和按客户升级，代价是大量实例的升级、容量和运维自动化。

## Agent 连接与治理 [事实]

[Action Fabric 说明，2026-06-16](https://www.servicenow.com/community/servicenow-otto-articles/action-fabric-mcp-server-mcp-client-and-a2a-explained/ta-p/3557794)：MCP Server 向外部 agent 暴露工具，MCP Client 调用外部工具，A2A 用于 agent 协作。AI Gateway 记录 MCP 调用的用量、延迟和错误，但不管理 A2A 流量。

## Moveworks Agent Runtime：最值得研究的 JD

`JOB-NOW-008` 公开写出了工程问题 [事实，[JD](https://careers.servicenow.com/jobs/jbr0002793/software-engineer-agentic-systems-moveworks/)]：

| 问题 | JD 中的做法 | 难点 |
|---|---|---|
| 一个会话由哪个 worker 执行 | DynamoDB conditional write 实现 lease，加 heartbeat | 旧 worker 恢复后可能继续写 |
| 进程崩溃 | checkpoint 恢复 | tool 已执行但结果未保存 |
| 消息顺序 | SQS FIFO、Kafka | 重复投递与乱序 |
| 等待用户或长任务 | 持久化 state machine | 超时、取消和恢复 |
| 跨异步边界排查 | OpenTelemetry tracing | 会话持续数分钟甚至更久 |

JD 直接说明这是 distributed systems 岗位，不是 ML 岗位。

## Agent Evaluation：公司公开承认未解决的问题

**EnterpriseOps-Gym**（[论文](https://arxiv.org/pdf/2603.13594)、[公司文章，2026-04-09](https://www.servicenow.com/workflow/ai/measuring-what-matters-enterprise-ai.html)）

- 1,150 个企业任务、512 个工具、164 张数据库表。
- 论文中表现最好的模型平均任务成功率为 37.4%。
- 给出专家计划后，表现提高 14–35 个百分点，说明 planning 是主要瓶颈。
- 30 个应当拒绝的任务中，最好的模型只有 53.9% 能干净拒绝。
- [仓库 README](https://raw.githubusercontent.com/ServiceNow/EnterpriseOps-Gym/271f2c357f763376997dfd16807fcde2474ae41b/README.md) 显示代码、Docker 环境和 60% 的公开数据可用。README 与论文的最高分不一致，引用时要注明版本。

**正式岗位需求**：[Software Engineer, Agent Eval Platform](https://careers.servicenow.com/jobs/jbr0004053/software-engineer-agent-eval-platform/) 要建设可重复的有状态模拟环境、高并发评测调度、trace 数据模型和 judge 校准。

**与你的连接**：Catalyst 的正确拒答率从 27.3% 升到 45.5%，仍有过半失败。你研究的是同一类问题，只是场景从金融归因换成会改变数据的企业操作。

## 值得长期学习

幂等性、lease 与 fencing、checkpoint、tracing、可重复测试环境、统计上可靠的评测。Agent 框架会换，这些问题会保留。[推断]
