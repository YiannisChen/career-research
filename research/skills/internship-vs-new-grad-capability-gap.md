# Internship、New Grad、有经验岗位的能力差距

日期 2026-12-24。数据：[level_comparison.csv](../../data/new-grad/level_comparison.csv)，脚本 [compare.py](../../tools/new_grad/compare.py)。

## 怎么读这些数字

- 百分比 = JD 正文里**出现**该词表的比例，不是录用门槛，也不代表熟练度。词表匹配会有误判。
- 前三列是**同一批 9 家公司**（Affirm、Anduril、C3 AI、DoorDash、Notion、Palantir、Scale AI、Stripe、Verkada）同日发布的 JD，每家每级最多 8 条。样本小，偏创业与平台公司，差 15 个百分点以内不要当结论。
- 第四列是全部入门级 New Grad，公司更杂。

## Capability（能做成什么事）

| | 实习 (35) | New Grad (22) | 有经验 (64) | 全部 New Grad (136) |
|---|---|---|---|---|
| 系统与架构设计 | 26% | 0% | 50% | 28% |
| 调试陌生系统与根因分析 | 17% | 27% | 27% | 41% |
| 分布式系统推理 | 11% | 27% | 53% | 29% |
| 可靠性与运维 | 31% | 73% | 78% | 52% |
| 性能分析与优化 | 49% | 73% | 62% | 54% |
| 测试与代码质量 | 49% | 50% | 66% | 68% |
| 评测设计 | 3% | 9% | 16% | 10% |
| 需求到技术方案 | 26% | 50% | 47% | 38% |
| 安全与权限 | 51% | 55% | 55% | 40% |
| 数据建模与数据系统 | 23% | 36% | 55% | 51% |
| Owner 意识与独立交付 | 60% | 77% | 86% | 69% |
| 使用并校验 AI 编码工具 | 17% | 36% | 17% | 55% |
| 构建 LLM / Agent 功能 | 14% | 9% | 36% | 45% |

## Skill（会用什么工具）

| | 实习 (35) | New Grad (22) | 有经验 (64) | 全部 New Grad (136) |
|---|---|---|---|---|
| Python | 66% | 73% | 62% | 61% |
| Java | 46% | 50% | 34% | 41% |
| C++ | 37% | 41% | 20% | 41% |
| Go | 14% | 45% | 19% | 27% |
| JavaScript / TypeScript | 60% | 59% | 20% | 46% |
| SQL | 20% | 27% | 30% | 36% |
| Databases / storage | 31% | 59% | 27% | 38% |
| Cloud (AWS / GCP / Azure) | 34% | 41% | 38% | 40% |
| Testing / code quality | 29% | 36% | 55% | 51% |
| Observability / reliability | 26% | 64% | 61% | 38% |
| Distributed systems | 6% | 23% | 52% | 24% |
| Kubernetes / containers | 6% | 5% | 33% | 12% |
| LLM / GenAI | 23% | 9% | 30% | 35% |
| Agents / tool use | 9% | 5% | 31% | 24% |
| Model evaluation | 3% | 5% | 14% | 10% |
| AI coding tools | 11% | 27% | 14% | 44% |

与此前更大但不同批次的样本相比（[实习 267](../../data/jobs-intern.csv)、[有经验 423](../../data/jobs-experienced-sample.csv)）方向一致：Python 在各级最常见；Observability/reliability、Distributed systems、Kubernetes 在有经验岗位明显更高。

## 五个问题

**1. 三级共通的技能？** Python 与一门静态语言（Java、C++ 或 Go）、测试与代码质量、数据库与云的基本功、书面与口头沟通。

**2. New Grad 比实习多要什么？** 同公司样本里：可靠性与运维、从需求到方案、性能、对 AI 编码工具产出的校验。实习偏“完成一个明确的项目”，New Grad 偏“进入生产系统并对它负责”。[推断] 有经验岗位再加系统设计（New Grad 为 0%，有经验 50%）和分布式推理。

**3. AI 时代仍耐用的能力？** 调试陌生系统、系统与数据建模、可靠性、性能分析、评测设计、把模糊需求变成可验证的方案。理由：它们在有经验岗位出现率高或不低于初级，并且是审查 AI 产出所需的能力。后半句是判断，没有数据能证明。

**4. 普通 SWE 越来越需要哪些 AI 技能？** (a) 用 AI 编码工具并对结果负责：全部 New Grad 中约一半提到；(b) 在产品里集成 LLM 或 Agent：约三分之一提到 LLM；(c) 评测：约一成。模型训练不在普通 SWE 要求里。

**5. 项目能补什么，什么要长期训练？**

| 能力 | 项目能否补 | 做到什么算数 |
|---|---|---|
| 评测设计 | 能 | 有数据集、指标、基线、失败分类和回归门槛 |
| 可靠性与运维 | 大部分能 | 注入故障，有重试、幂等、监控、复盘记录 |
| 性能分析 | 能 | 压测、profile、前后对比数字 |
| 需求到方案 | 部分能 | 有真实用户反馈和被否决的方案 |
| 使用并校验 AI 工具 | 能 | 能解释每个关键改动、有测试兜底 |
| 调试陌生系统 | 需长期 | 给陌生开源项目修 bug，持续半年以上 |
| 系统设计与分布式推理 | 需长期 | 课程加持续实现；项目只能演示局部 |
| DSA | 需长期 | 不是项目能替代的面试门槛 |

## 能力对应什么业务问题

| 团队问题 | 关键能力 | 现有岗位例子 |
|---|---|---|
| Agent 替用户执行操作，不能越权、重复扣款 | 权限、幂等、评测、审计 | Sierra Agent、ServiceNow Moveworks、Salesforce |
| 大规模服务要稳定且可回滚 | 可靠性、分布式、调试 | Amazon Dedicated Cloud、Palantir Production Infrastructure |
| 数据库与检索要快且结果正确 | 数据建模、性能、一致性 | Palantir Query Engines、Amazon Database、ServiceNow Search Infrastructure |
| 产品要从客户反馈快速迭代 | 需求翻译、全栈、测试 | Notion、Affirm、Scale AI |
| 模型要低成本低延迟上线 | 性能分析、系统 | NVIDIA 推理（要求硕士加 2 年经验）、Quora ML Platform |
