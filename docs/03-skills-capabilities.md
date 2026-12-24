# 能力地图

**能力**是能判断什么，可以跨公司、跨产品迁移，需要反复实践。**技能**是会用什么工具，几周可以补上。面试先查技能，录用和成长看能力。

能力分三类：**CS 基础**和**工程判断**要长期训练；**可迁移能力**主要靠项目积累。优先级 P0 现在就练，P1 随主项目练，P2 按投递方向加深，P3 暂不投入。

## 从业务到能力

<!-- knowledge:map -->
| 业务需要 | 工程问题 | 技术壁垒（推断） | 能力 | 产品 | 岗位 | 项目 |
|---|---|---|---|---|---|---|
| Agent 不能重复办事，也不能做到一半丢掉 | 持久化执行、幂等、超时后核对、崩溃恢复 | 副作用发生了但结果没存下来时，没有通用答案 | 可靠后端：幂等、并发与恢复、可观测性与排障、操作系统、网络与分布式基础 | [Amazon Bedrock AgentCore](../products/aws-bedrock-agentcore/README.md)、[Microsoft Foundry](../products/microsoft-foundry/README.md)、[Moveworks](../products/servicenow-moveworks/README.md) | T4 T1 | M1 M2 M3 |
| Agent 不能越权读改数据 | 身份传递、授权、审批、审计 | 权限要沿用企业已有的数据和组织模型 | 授权、身份与审计、检索与上下文权限 | [ServiceNow AI Platform](../products/servicenow-ai-platform/README.md)、[Notion AI](../products/notion-ai/README.md)、[Microsoft Foundry](../products/microsoft-foundry/README.md)、[Snowflake Cortex](../products/snowflake-cortex/README.md) | T3 T5 | M4 |
| 改了模型、提示词或代码后不能悄悄变差 | 评测集、基线、发布门槛、失败分类 | 能代表真实失败的测试集和可信的期望值要长期积累 | 评测与回归、调试与核验 AI 代码 | [MLflow](../products/databricks-mlflow/README.md)、[Snowflake Cortex](../products/snowflake-cortex/README.md) | T5 T3 | M4 |
| 数据层要扛得住事务与规模 | 一致性、冲突处理、扩展、尾延迟 | 长期运维积累的故障经验和数据库内核能力 | 数据建模与事务、操作系统、网络与分布式基础、性能、延迟与成本 | [Amazon Aurora DSQL](../products/amazon-aurora-dsql/README.md)、[Lakebase](../products/databricks-lakebase/README.md) | T2 T1 | M1 M5 |
| 出错要查得清，花费要算得清 | 追踪、指标、成本归因、告警 | 跨异步边界把一次执行串起来，并控制记录量 | 可观测性与排障、性能、延迟与成本 | [MLflow](../products/databricks-mlflow/README.md)、[Amazon Bedrock AgentCore](../products/aws-bedrock-agentcore/README.md) | T2 T4 T6 | M3 M5 |
<!-- /knowledge -->

岗位编号见[目标岗位](02-target-roles.md)，M1–M5 见[项目路线](04-project-roadmap.md)。

## 6 份 JD 共同要什么

● 基本要求　◐ 写在职责里　○ 加分　空白为未提及

<!-- knowledge:signals -->
| JD 要求 | T1 DoorDash | T2 Amazon | T3 ServiceNow | T4 Moveworks | T5 Notion | T6 Quora |
|---|---|---|---|---|---|---|
| 一门主语言 | ● | ● | ● | ● |  | ● |
| 数据结构与算法 | ● | ● |  |  | ● |  |
| 数据库与数据建模 | ● | ○ | ● | ● | ● |  |
| 测试与 code review | ● | ◐ | ◐ |  |  |  |
| 使用并核验 AI 编码工具 | ○ | ● | ● |  | ● |  |
| 监控、排障或 on-call | ○ | ◐ | ◐ | ◐ | ◐ | ◐ |
| 分布式与并发 |  | ◐ | ○ | ● | ● | ◐ |
| 性能、延迟或成本 | ○ |  | ○ |  | ◐ | ◐ |
| AI 评测 |  |  |  |  | ◐ |  |
<!-- /knowledge -->

T4 的数据库与分布式属于“至少深入 3 项”的可选项；T6 的语言可以入职后快速学。

**三个判断**

1. **运维意识是唯一六份都出现的能力。** 只会写功能不够，要能说明它坏了怎么办。
2. **AI 编码能力等于核验能力。** 用工具是起点，判断输出对错才是要求。
3. **评测是差异点，不是门槛。** 它能让项目更突出，但不能替代算法和后端基本功。

更大样本的方向一致：

| 信号 | 数据 | 含义 |
|---|---|---|
| 实习要求段落 | Python 62%，C++ 43%，Java 30%，算法 25%（128 份） | 先精通一门主语言 |
| 可靠性与运维，同 9 家公司 | 实习 31%，New Grad 73%，有经验 78% | 从实习到全职的最大台阶 |
| 分布式推理，同 9 家公司 | 实习 11%，New Grad 27%，有经验 53% | 尽早打基础，不必一次到位 |
| 入门级 JD 提到 AI 编码工具 | 2023–2024 年 6%，现在 55% | 已成常态；两批雇主不同，不能当精确涨幅 |

来源：[技能统计](../research/skills/phase-1b-skill-demand.md)、[三级对比](../research/skills/internship-vs-new-grad-capability-gap.md)、[历史周期](../research/market-trends/2024-2027-historical-recruiting.md)。

## 能力清单与优先级

“主投 JD”“标尺 JD”是上表里提到该能力的岗位数。水平：1 了解，2 有帮助时能完成，3 独立完成，4 有压力时仍能完成并解释取舍。起点为自评，2027 年 1 月用基线测试校正。

<!-- knowledge:capabilities -->
| 优先级 | ID | 能力 | 类型 | 主投 JD | 标尺 JD | 起点 | 2027-06 | 可验证的证据 | 怎么练 |
|---|---|---|---|---|---|---|---|---|---|
| **P0** | CAP-01 | 限时独立编码 | CS 基础 | 2/3 | 1/3 | 1–2 | 4 | 连续 20 道陌生 Medium，至少 14 道在 30 分钟内完成 | 不用 AI，先写可行解，隔天重写 |
| **P0** | CAP-02 | 写类、测试、应对需求变化 | CS 基础 | 0/3 | 0/3 | 1–2 | 4 | 45 分钟写出小类、补测试并改一次需求 | rolling counter、KV store、LRU |
| **P0** | CAP-03 | 英文边写边讲 | CS 基础 | 0/3 | 0/3 | 2 | 4 | 至少 6 次英文 mock 记录 | 每题口述假设、复杂度和测试 |
| **P0** | CAP-04 | 调试与核验 AI 代码 | 工程判断 | 3/3 | 1/3 | 2 | 3–4 | 失败记录：AI 错在哪，怎样发现 | 先预测会坏在哪里，再运行 |
| **P1** | CAP-05 | 可靠后端：幂等、并发与恢复 | 可迁移能力 | 2/3 | 3/3 | 2 | 3 | 故障注入报告，重复副作用次数为可核对的数字 | 主项目 M1–M3 |
| **P1** | CAP-06 | 系统设计与取舍 | 工程判断 | 0/3 | 0/3 | 1–2 | 3 | 两页设计文档，写明放弃的方案和原因 | 每个里程碑一份 |
| **P1** | CAP-07 | 评测与回归 | 可迁移能力 | 0/3 | 1/3 | 2–3 | 4 | 有基线、有失败分类、期望值独立于被测系统的回归测试 | 主项目 M4 |
| **P1** | CAP-08 | 授权、身份与审计 | 可迁移能力 | 0/3 | 0/3 | 1 | 3 | 越权测试集，包含故意配错权限时应当失败的用例 | ServiceNow 概念 Lab、PostgreSQL 行级安全、主项目 M4 |
| **P1** | CAP-09 | 可观测性与排障 | 可迁移能力 | 3/3 | 3/3 | 1 | 3 | 用一条 trace 和指标定位一次注入的故障 | 主项目接入 OpenTelemetry；MLflow Lab |
| **P1** | CAP-11 | 数据建模与事务 | CS 基础 | 3/3 | 2/3 | 2 | 3 | 解释两种隔离级别下的一次异常，并用测试复现 | PostgreSQL 事务隔离、主项目 M1 |
| **P2** | CAP-10 | 性能、延迟与成本 | 可迁移能力 | 2/3 | 2/3 | 1 | 2–3 | 一次压测与优化前后对比，写明环境和重复次数 | 主项目 M5 |
| **P2** | CAP-12 | 操作系统、网络与分布式基础 | CS 基础 | 0/3 | 0/3 | Unknown | 2–3 | 不看资料解释超时、部分失败、锁与 fencing | OSTEP 并发章节、MIT 6.5840 选读 |
| **P2** | CAP-13 | 检索与上下文权限 | 可迁移能力 | 0/3 | 0/3 | 2 | 3 | 撤权后检索结果不再泄漏的测试 | Notion AI 概念 Lab；主项目扩展 |
<!-- /knowledge -->

优先级不只看 JD 次数。理由如下：

<!-- knowledge:why -->
| 能力 | 优先级的理由 |
|---|---|
| CAP-01 限时独立编码 | 面试先过这一关，3 个主投岗里 2 个写明数据结构与算法 |
| CAP-02 写类、测试、应对需求变化 | 编码面常见形式是写小类再逐步加需求（早期面经研究） |
| CAP-03 英文边写边讲 | 所有岗位的面试都用到；JD 表格不体现，但卡住任何一轮 |
| CAP-04 调试与核验 AI 代码 | 3 个主投岗都涉及测试或核验 AI 输出 |
| CAP-05 可靠后端：幂等、并发与恢复 | 主项目的核心；T4 标尺岗位直接考，支付、工作流、调度都用得上 |
| CAP-06 系统设计与取舍 | 2029 全职与实习项目深挖都要讲清放弃了什么 |
| CAP-07 评测与回归 | 差异点而不是门槛；Catalyst 已有基础 |
| CAP-08 授权、身份与审计 | JD 表格没有单列；来自定位和产品研究，企业 Agent 要改真实记录 |
| CAP-09 可观测性与排障 | 6 份代表 JD 全部出现监控、排障或 on-call |
| CAP-11 数据建模与事务 | T1、T3、T4、T5 列为基本要求 |
| CAP-10 性能、延迟与成本 | 多为加分项，入职后深化 |
| CAP-12 操作系统、网络与分布式基础 | 长期积累；上半年只学主项目用到的部分 |
| CAP-13 检索与上下文权限 | 只在投 AI 产品方向时提权重；不再给 Catalyst 增加检索功能 |
<!-- /knowledge -->

## 工具与框架技能

<!-- knowledge:skills -->
| 优先级 | ID | 技能 | 服务于 | 起点 | 什么时候学 |
|---|---|---|---|---|---|
| P0 | SKL-01 | Python，含 asyncio | CAP-01 CAP-02 CAP-05 | 2 | 现在起，面试主语言 |
| P1 | SKL-02 | PostgreSQL、事务、索引 | CAP-11 CAP-05 | 2 | 主项目 M1 |
| P1 | SKL-03 | Docker、CI、一个云平台 | CAP-04 CAP-09 | 2 | CI 在 M1；云部署可删减 |
| P1 | SKL-04 | OpenTelemetry 与 metrics | CAP-09 | 1 | 主项目 M2–M3 |
| P1 | SKL-09 | LLM API、工具调用与结构化输出 | CAP-05 CAP-07 | Unknown | 主项目 M1 起 |
| P2 | SKL-05 | Java | CAP-02 | 2 | 保持能读能改 |
| P2 | SKL-06 | PyTorch 与 ML 基础 | CAP-10 | 1–2 | 决定投 MLE 或 ML Platform 时 |
| P2 | SKL-10 | MLflow tracing 与 evaluate | CAP-07 CAP-09 | Unknown | 做 MLflow Lab 时 |
| P3 | SKL-07 | Go / C++ | CAP-12 | 0–1 | 目标岗位确定后 |
| P3 | SKL-08 | Spark / Iceberg | CAP-11 | 0–1 | 冲数据团队时 |
<!-- /knowledge -->

## 实习与 New Grad 的差别

| | 2028 实习 | 2029 New Grad |
|---|---|---|
| 要证明 | 能学、能写、能讲清一个项目 | 能在生产系统里负责一块 |
| 面试重点 | 在线测评、算法、项目深挖 | 加上设计、调试陌生代码、ownership |
| 核心材料 | 主项目与基本功 | 实习成果、故障与取舍 |

下一步：[产品知识库](../products/README.md)、[项目路线](04-project-roadmap.md)、[学习路线](06-learning-roadmap.md)
