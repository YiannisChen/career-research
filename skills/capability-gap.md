# 个人能力差距清单

> **Preliminary Findings**：本页来自第一批研究，样本只有 22 份 JD。其中的优先级、匹配度、个人建议和项目内容暂不作为决策依据。最新市场研究见 [Phase 1B 跨公司总结](../market-trends/phase-1b-cross-company-summary.md)。

依据：项目内 5 份个人资料（2026 年 12 月）和 [22 份 JD 统计](skill-frequency.md)。当前水平来自你的自述，尚未经过测试，1 月应先做基线测试。

等级：0 没接触，1 了解，2 能在帮助下完成，3 能独立完成，4 能在压力下完成并解释取舍。

## 能力（Capabilities）：需要长期练习

| ID | 能力 | 需求频率 | 覆盖岗位 | 当前 | 目标 | 优先级 | 可验证证明 | 训练方式 |
|---|---|---|---|---|---|---|---|---|
| CAP-01 | 限时独立编码 | DSA 41%，面试几乎都考 | SWE、AI、MLE、Infra | 1–2 | 4 | P0 | 25–30 分钟完成陌生 Medium 的录屏与通过率 | 不用 AI，先写可行解；隔天重写 |
| CAP-02 | 写类并逐步扩展（OOP） | 23%，Databricks 面经反复出现 | SWE、Infra | 1–2 | 4 | P0 | LazyArray、rolling counter、KV store 等从零实现 | 45 分钟：接口、测试、扩展需求 |
| CAP-03 | 英文边写边解释 | 沟通 77% | 全部 | 2 | 4 | P0 | 每两周一次 mock 录像 | 每题口述假设、复杂度与测试 |
| CAP-04 | 测试、调试与 code review | 27% | 全部 | 2 | 3–4 | P0 | 自己发现并修复的 bug 记录、CI | 审查 AI 代码，先预测失败再运行 |
| CAP-05 | 并发与故障语义 | 23%，正式岗更高 | Backend、AI Infra | 2 | 3 | P1 | crash test 证明没有重复副作用 | 手写 lease、retry、idempotency |
| CAP-06 | 系统设计与取舍 | ServiceNow 明确要求 | SWE、Infra | 1–2 | 3 | P1 | 设计文档含放弃的方案与数据 | 每月一份两页设计文档 |
| CAP-07 | AI evaluation | 18%，正式岗常见 | AI、MLE、AI Infra | 2–3 | 4 | P1 | 可复现 benchmark、误差区间、judge 校准 | 延伸 Catalyst |

## 技能（Skills）：可在较短时间补上

| ID | 技能 | 需求频率 | 当前 | 目标 | 优先级 | 学习成本 | 说明 |
|---|---|---|---|---|---|---|---|
| SKL-01 | Python 熟练度，含 asyncio | 73% | 2 | 4 | P0 | 中 | 面试主语言 |
| SKL-02 | PostgreSQL、transactions、indexes | 32% | 2 | 3 | P1 | 中 | 从 SQLite 迁移到 Postgres |
| SKL-03 | Docker、CI、一个 cloud | 23% | 2 | 3 | P1 | 低至中 | Docker 有基础，补 CI 与部署 |
| SKL-04 | OpenTelemetry、metrics | 23%（运维类合计） | 1 | 3 | P1 | 低 | 项目中自然使用 |
| SKL-05 | Java | 64%（多为任选） | 2 | 2–3 | P2 | 中 | 保持能读能改 |
| SKL-06 | PyTorch 与 ML 基础 | ML 27%，框架 5% | 1–2 | 2–3 | P2 | 中 | 决定投 MLE 时再升为 P1 |
| SKL-07 | Go / C++ | 23% / 45%（多为任选） | 0–1 | 1 | P3 | 高 | 上半年不投入 |
| SKL-08 | Spark / Iceberg | 实习 JD 未要求 | 0–1 | 1 | P3 | 高 | 冲 Databricks 数据团队时再学 |

## 同时覆盖 SWE、AI Engineer 和 MLE 的能力

CAP-01、CAP-03、CAP-04 和 SKL-01 四项。它们应占上半年大部分时间。

## 你已经有、但表达不足的优势

- **先确认真实状态再重试**：区块高度、nonce、on-chain receipt 对应分布式系统中的 reconciliation 和 idempotency。
- **愿意删掉没有收益的复杂方案**：四种检索对比后保留 FTS5。
- **跨组件排查**：从界面一直加载追到完成事件未处理。

## 最大可信度风险

“约 90% 的代码由 AI 生成”不必隐瞒，但必须做到三点：能关掉 AI 改一个核心模块；能说明每个关键决定；能展示自己发现的失败。否则 project deep dive 会暴露问题。
