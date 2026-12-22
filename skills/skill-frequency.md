# 高频技术要求统计

> **Preliminary Findings**：本页来自第一批研究，样本只有 22 份 JD。其中的优先级、匹配度、个人建议和项目内容暂不作为决策依据。最新市场研究见 [Phase 1B 跨公司总结](../market-trends/phase-1b-cross-company-summary.md)。

调研日期 2026-12-22

## A. Early Career 样本（22 份 JD）

Databricks 5 份，ServiceNow 8 份，Adobe 9 份。包含 Intern、New Grad 和一份 0–2+ 年岗位。人工标注，必需与加分都算“提到”；举例式的“Java、Python 或 C++”会分别计数。样本不是随机抽样，百分比只描述这 22 份。

| 要求 | JD 数 | 占比 | Databricks (5) | ServiceNow (8) | Adobe (9) |
|---|---|---|---|---|---|
| 至少一门通用语言 | 19 | 86% | 5 | 8 | 6 |
| 沟通与协作 | 17 | 77% | 3 | 5 | 9 |
| Python | 16 | 73% | 4 | 7 | 5 |
| Java | 14 | 64% | 4 | 5 | 5 |
| C++ | 10 | 45% | 4 | 3 | 3 |
| 使用并验证 AI 工具 | 10 | 45% | 0 | 6 | 4 |
| Data structures & algorithms | 9 | 41% | 4 | 3 | 2 |
| JavaScript / TypeScript / 前端 | 8 | 36% | 0 | 4 | 4 |
| LLM / agent 应用 | 8 | 36% | 0 | 5 | 3 |
| SQL 或 database | 7 | 32% | 2 | 4 | 1 |
| ML 基础 | 6 | 27% | 1 | 1 | 4 |
| API 开发（REST/gRPC） | 6 | 27% | 0 | 5 | 1 |
| Testing / code review | 6 | 27% | 0 | 3 | 3 |
| OOP | 5 | 23% | 4 | 1 | 0 |
| Distributed systems / concurrency | 5 | 23% | 1 | 4 | 0 |
| Go | 5 | 23% | 0 | 5 | 0 |
| Cloud（AWS/Azure/GCP） | 5 | 23% | 0 | 4 | 1 |
| CI/CD、监控、on-call | 5 | 23% | 0 | 5 | 0 |
| Evaluation | 4 | 18% | 0 | 2 | 2 |
| PyTorch / TensorFlow（明确写出） | 1 | 5% | 0 | 0 | 1 |

### 读法

1. Python 和 Java 最常出现，但多数 JD 接受任一主流语言。先把 Python 练到能限时独立编码，比同时学三门语言更有用。
2. “验证 AI 工具输出”出现在近一半样本中，已是明确要求。你 90% 代码由 AI 生成的经历，需要用测试、设计决定和现场改代码来证明掌握程度。
3. PyTorch 只在一份 JD 中点名。它对 MLE 方向必要，对 SWE 和多数 AI Engineer 实习不是门槛。
4. Evaluation 在 Early Career 中只有 18%，在团队正式岗中更常见，适合用来区分候选人，不能替代 DSA。

## B. 正式岗位样本（用于判断团队长期需要）

关键词自动匹配，2026-12-22 从官方招聘站抓取。多数为 Senior 或以上，**不能当作实习要求**。

| 关键词 | Databricks (44) | ServiceNow (92) | Adobe (33) |
|---|---|---|---|
| Reliability / latency / performance | 34（77%） | 78（85%） | 20（61%） |
| Distributed / large-scale systems | 31（70%） | 39（42%） | 13（39%） |
| Agents | 19（43%） | 61（66%） | 17（52%） |
| Observability / on-call | 18（41%） | 59（64%） | 16（48%） |
| LLM / GenAI | 14（32%） | 58（63%） | 13（39%） |
| Python | 8（18%） | 49（53%） | 19（58%） |
| Cloud | 13（30%） | 18（20%） | 16（48%） |
| Kubernetes | 9（20%） | 23（25%） | 9（27%） |
| Evaluation | 8（18%） | 33（36%） | 7（21%） |
| Java | 8（18%） | 39（42%） | 10（30%） |
| Go | 9（20%） | 25（27%） | 未记录 |
| SQL | 8（18%） | 7（8%） | 10（30%） |
| Retrieval / RAG | 5（11%） | 20（22%） | 未记录 |
| Spark | 7（16%） | 未记录 | 12（36%） |
| PyTorch | 2（5%） | 未记录 | 6（18%） |
| GPU / inference | 7（16%） | 11（12%） | 6（18%） |

限制：ServiceNow 样本含同一岗位的多地点或重复发布；Adobe 只取到搜索结果的一部分；Databricks 样本按职位名去重。关键词也可能来自团队介绍，不一定是任职要求。
