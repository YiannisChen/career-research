# Project 建议与 Catalyst 评估

> **Preliminary Findings**：本页来自第一批研究，样本只有 22 份 JD。其中的优先级、匹配度、个人建议和项目内容暂不作为决策依据。最新市场研究见 [Phase 1B 跨公司总结](../market-trends/phase-1b-cross-company-summary.md)。

调研日期 2026-12-22

## 选择

上半年只做一个主项目和一个延伸：**PRJ-01 为主，PRJ-02 延伸 Catalyst**。PRJ-03 保留到你决定冲 Databricks 数据方向时再做。三个都做会挤掉独立编码训练。

## PRJ-01：Crash-safe Agent Runtime（主项目）

**业务问题**：企业 agent 会创建工单、发审批、改权限。如果进程在工具执行后、保存结果前崩溃，重试可能造成重复操作。

**需求依据**：[Moveworks Agentic Systems JD](https://careers.servicenow.com/jobs/jbr0002793/software-engineer-agentic-systems-moveworks/) 明确列出 lease、checkpoint、有序消息、取消与 tracing。

**最小范围**
1. PostgreSQL 保存 run、step 和 event。
2. 多个 worker 通过 lease 抢占任务，用 fencing token 拒绝过期 worker 写入。
3. 工具调用使用 idempotency key；无法幂等的工具先查询真实状态再决定重试。
4. 支持 pause、resume、cancel 和 timeout。
5. 用模拟的 ticket、approval 服务测试，不先接真实 SaaS。
6. OpenTelemetry 记录一次 run 的完整路径。

**独立性要求**：lease、state transition 和 recovery 三个模块自己手写，不让 agent 生成。AI 可以写前端、样板代码和测试草稿。

**量化结果**

| 指标 | 实验 |
|---|---|
| 重复副作用次数 | 在每个 step 的前、中、后随机 kill worker |
| 恢复时间 p50 / p95 | 不同 lease 时长与 heartbeat 间隔 |
| 吞吐与数据库负载 | 1、4、16 个 worker |
| 误接管次数 | 注入网络暂停与时钟偏差 |

先用朴素 retry 做 baseline。不要预先承诺结果。

**可被追问的取舍**：为什么不用 Temporal；PostgreSQL 与 SQS/Kafka 的边界；at-least-once 为什么不等于 exactly-once；lease 太短或太长的后果。

**与你的连接**：节点恢复、nonce、receipt 核对和 Catalyst 的 SSE replay。

**停止条件**：如果只能展示成功流程，没有故障注入结果，就先不要增加功能。

## PRJ-02：Abstention & Policy Eval（Catalyst 延伸）

**业务问题**：agent 在没有权限、资源不存在或证据不足时应该停下，不应尝试完成任务。

**需求依据**：ServiceNow 的 [EnterpriseOps-Gym](https://arxiv.org/pdf/2603.13594) 显示，30 个不可行任务中最好的模型只有 53.9% 能干净拒绝。

**最小范围**
1. 在公开数据中先跑通一个 domain，记录 commit、模型和费用。
2. 比较三种做法：只靠 prompt；执行前由代码检查权限与资源；代码检查加模型判断。
3. 同时统计正确拒绝和错误拒绝。只看拒绝率会奖励什么都不做的 agent。
4. 人工标注一小批 trace，检查 LLM judge 与人工的一致性。
5. 把回归测试放进 CI，每次只跑小样本。

**注意**
- 30 个不可行任务太少，需要自建变体，并与官方结果分开报告。
- 同一任务的多次运行不独立，应按任务做 bootstrap。
- [官方 README](https://github.com/ServiceNow/EnterpriseOps-Gym) 称任务平均约 89k tokens context，完整跑多个模型可能很贵。先用几条任务测实际费用，再定预算。

**成果**：公开报告、可复现脚本，以及有机会提交到上游的 issue 或 PR。

## PRJ-03：Fresh Analytics over Postgres（可选）

**业务问题**：分析查询既要快，又不能漏掉刚提交的数据。

**需求依据**：Databricks [LTAP 设计](https://www.databricks.com/en/blog/lakebase-ltap-rethinking-database-storage)；Adobe 的 Iceberg 数据湖也处理并发与新鲜度问题。

**最小范围**：Postgres logical replication 写入 Parquet 或 Iceberg；查询时按 LSN 合并未落盘变更；与定时 CDC 比较 freshness、延迟和存储放大；加入 crash 与 schema change 测试。

**适合人群**：愿意投入数据库方向时。它对 ServiceNow AI Engineering 的直接帮助小于前两个项目。

## 横向比较

1–5 分，5 分最好 **[推断]**。

| | 真实需求 | 技术深度 | 独立可行性 | 可量化 | 与背景衔接 | 目标岗位覆盖 | 合计 |
|---|---|---|---|---|---|---|---|
| PRJ-01 Agent Runtime | 5 | 5 | 4 | 5 | 5 | 5 | 29 |
| PRJ-02 Abstention Eval | 5 | 4 | 4 | 5 | 5 | 4 | 27 |
| PRJ-03 Fresh Analytics | 4 | 5 | 2 | 5 | 2 | 3 | 21 |

## Catalyst：保留、修补、停止

| 部分 | 判断 | 理由 |
|---|---|---|
| Evidence verification 与对照实验 | 保留并讲深 | 最能体现工程判断 |
| 事务化 run 与持久化 SSE replay | 保留，核心部分手工重写 | 可以自然引出 PRJ-01 |
| Correct abstention 45.5% | 重点修补 | 过半不可答场景仍失败 |
| 检索方案 | 停止增加 | 已证明复杂方案当轮没有明确收益 |
| 更多 agent 角色 | 停止增加 | 没有证据表明会改善结果 |

**面试前必须补清楚的数字**
- 216 次运行分为两种配置，每种 108 次。但 37.6% 和 22.5% 都不能由 108 得到整数，说明分母不是全部运行。要写明分母，例如只计算给出归因的运行。
- 27.3% 与 45.5% 符合 9/33 与 15/33，也符合 3/11 与 5/11。**这是反推，需用原始数据确认。** 如果确实只有 11 个不可答场景，这个提升的不确定性很大。
- 36 个交易场景重复三次，不等于 108 个独立样本。应按场景计算置信区间。

## 开源项目

| 项目 | 为什么 | 第一步 | 适合度 |
|---|---|---|---|
| [MLflow](https://github.com/mlflow/mlflow) | Databricks Foundation Model Inference 岗位把其贡献列为加分；Python；agent trace 与 evaluation | 复现一个 tracing 或 evaluation bug | 首选 |
| [EnterpriseOps-Gym](https://github.com/ServiceNow/EnterpriseOps-Gym) | 与 PRJ-02 直接相关 | 跑通一个 domain，记录文档或复现问题 | 首选 |
| [Unity Catalog](https://github.com/unitycatalog/unitycatalog) | 数据与 AI 权限治理；Java | 先读权限检查路径 | 次选 |
| [Neon](https://github.com/neondatabase/neon) | Lakebase 的技术基础；Rust | 只读 WAL 到 page 的路径 | 学习，不急于提 PR |

2026-11-06 的页面缓存中，MLflow 有约 1.5k open issues 和 679 个 open PR，review 可能较慢。本次没有核实具体 good first issue，选题前要查看最近合并记录。
