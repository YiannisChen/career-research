# AI 时代的行业与初级岗位机会

数据截至 2026-12-23。岗位快照来自 94 家公司的官方招聘接口，共 3,073 个美国工程岗位（按公司内标题去重）。历年实习数据来自 SimplifyJobs 公开列表。

## 结论

1. **AI 需求真实存在，但主要写给有经验的人。** OpenAI、Anthropic 和 Cohere 的 384 个工程岗位里，标题写明实习或 New Grad 的为 0。AI 基础设施公司为 0.9%，AI 应用公司为 3.2%。[事实，单日快照]
2. **初级岗位的入口在别处。** 企业 SaaS 为 8.5%，消费与金融科技平台为 5.3%。自动驾驶、机器人与国防为 8.9%，但 59 个非 PhD 初级岗位中有 24 个限制公民或 US person。[事实]
3. **初级岗位多以通用 SWE 招聘，AI 写在工作内容里。** 企业 SaaS 的 27 个非 PhD 初级岗位中有 19 个正文提到 LLM 或 agent。[事实]
4. **建议：用通用 SWE 与 Backend 岗位进入，用 agent、评测和推理相关能力取胜。** 不要只搜标题带 AI 的岗位。[推断]

![各行业初级岗位占比](charts/16-sector-entry-share.png)

12 月时多数实习岗位已经关闭，所以占比低于旺季，适合比较行业之间的差别，不适合当作全年水平。

## 六类雇主

| 行业 | 在招工程岗位 | 初级占比 | 有初级岗位的公司 | 证据与 2027–29 判断 |
|---|---|---|---|---|
| Big Tech | 不在快照中 | 见下表 | 见下表 | 招聘量仍最大。2026 年四大厂 CapEx 指引合计约 $7,200–7,400 亿，2027 年 Alphabet 与 Amazon 表示继续增加（[二手汇总](https://www.useluminix.com/reports/industry-analysis/hyperscaler-capex-q3-2026)）。CapEx 不等于招人 |
| AI 基础设施 | 222 | 0.9% | 2 / 8 | 资金充足，senior 占 58%。初级机会很少，适合作为第二份工作的方向 |
| AI 模型公司 | 384 | 0% | 0 / 3 | OpenAI 10 月时只有一个 0–1 年经验岗位（[第三方快照](https://applr.ai/en/blog/2026-10-15-how-to-get-into-openai-new-grad)），12 月标题中未见 New Grad |
| AI 应用公司 | 282 | 3.2% | 5 / 16 | 增长快但名额少。Sierra、Perplexity、Scale AI、Snorkel AI、LangChain 有初级岗位 |
| 企业 SaaS | 329 | 8.5% | 8 / 20 | agent 正在进入现有产品，且有校招体系。**性价比较高** |
| 数据与开发者平台 | 410 | 2.0% | 6 / 17 | 与 Backend 最匹配，但 12 月多已关闭；旺季须早投 |
| 传统企业采用 AI | 快照只有 2 家 | 见下表 | 见下表 | New Grad 条目增加，AI 内容上升最快。**容易被忽略** |

明细：[按行业](../../../data/cycle-intelligence/sector_roles_by_sector.csv)、[按角色](../../../data/cycle-intelligence/sector_roles_by_role.csv)、[交叉表](../../../data/cycle-intelligence/sector_roles_cross.csv)、[公司分类](../../../data/cycle-intelligence/company_sectors.csv)。

## 同一批公司的校招变化

2025 与 2026 年 8 月 1 日至 12 月 23 日，软件类条目，只算两年都出现的公司。

| 分组 | New Grad 变化 | 增加的公司占比 | 实习变化 | 标题含 AI 或 ML 的 New Grad 占比 |
|---|---|---|---|---|
| 全部 | +21%（308 家） | 40% | +1%（565 家） | 24.2% → 22.3% |
| **全部，不含国防航天** | **+8%（286 家）** | 37% | **−3%（545 家）** | 30.1% → 28.7% |
| 国防航天 | +69%（22 家） | 73% | +35%（20 家） | 1.8% → 6.5% |
| Big Tech | +35%（13 家） | 69% | +42%（16 家） | 35.1% → 25.0% |
| 传统企业 | +16%（22 家） | 50% | −7%（29 家） | 10.5% → 23.6% |
| 数据平台与 SaaS | −21%（8 家） | 25% | −27%（21 家） | 13.8% → 30.4% |

- **New Grad 增量约三分之二来自国防航天**，其中很多岗位要求公民身份或 clearance。对 F-1 学生应看“不含国防航天”一行。
- 公司的中位变化为 0。Big Tech 实习增加主要由 Tesla、Amazon、AMD 等少数公司推动。
- 传统企业与 SaaS 分组每年只有几十到两百条，百分比波动大。
- **SaaS 的初级岗位“占比高”与“同比减少”同时成立。** 它是较好的入口，不是正在扩张的入口。
- AI 创业公司的条目太少（每年不到 25 条），不能判断趋势。

完整数据见 [listing_same_company.csv](../../../data/cycle-intelligence/listing_same_company.csv)。2024 年与 2025 年之间收录方式改变，因此不比较更早的数量。

## 六类技能方向

| 方向 | 在招岗位 | 初级岗位（不含 PhD） | 判断 |
|---|---|---|---|
| AI Application Engineering | 380 | 29 | 初级机会最多的 AI 方向，其中 PhD 专属实习也多 |
| Agentic Systems | 113 | 3 | 需求明确，几乎不招初级。作为项目与面试的差异化能力 |
| AI Evaluation & Observability | 47 | 2 | 岗位少，多为 senior。能力可迁移到各类 AI 产品，适合作为副主线 |
| AI Infrastructure | 183 | 1 | 初级机会最少。通过 Backend 或 distributed systems 间接进入 |
| Backend & Distributed Systems | 904 | 19 | 需求总量大，是最稳的基础 |
| Enterprise AI Integration | 380 | 14 | senior 只占 30%，2–5 年经验者多。你此前排除 FDE，这一判断不变 |
| 通用 SWE | 1,066 | 62 | **初级岗位的主要入口** |

所有方向要求经验的中位数为 5–6 年。角色按标题分类，一个岗位只算一类。

实习标题中含 agent、LLM 或 applied AI 的比例由 5.4% 升到 7.8%，New Grad 由 3.6% 升到 5.7%。[SimplifyJobs，2025 到 2026 周期] 仓库另一索引显示标题含 agent 的实习减少（63 到 43 条），两者范围不同，因此只能说方向尚不一致。

## 外部证据

| 方向 | 内容 | 限制 |
|---|---|---|
| 支持扩大初级 | [IBM](https://www.ibm.com/think/news/entry-level-roles-get-reset-ai) 计划 2026 年美国初级招聘增至三倍；[Cloudflare](https://blog.cloudflare.com/one-year-later-1111-interns/) 2026 年已有约 750 名实习生，2027 年继续扩大 | IBM 无基数与结果；Cloudflare 为全球、全部职能，目标是 1,111 |
| 不支持 | [SignalFire](https://www.signalfire.com/blog/signalfire-state-of-talent-report-2026)：早期创业公司工程招聘比 2019 年高 7%，但初级招聘低约 76% | 专有数据 |
| 采用范围 | [Census](https://www2.census.gov/library/working-papers/2026/adrm/ces/CES-WP-26-25R.pdf)：信息业 38%、专业服务 34%、金融保险 30% 的企业在用 AI。用 AI 的企业中 95.7% 表示员工数没有变化 | 自报，采集于 2025-11 至 2026-02 |
| 需求预测 | Gartner 预计企业 agentic AI 支出 2027 年 $3,827 亿，其中 $3,807 亿为嵌入现有软件（[二手引用](https://softwarestrategiesblog.com/2026/12/07/roundup-agentic-ai-forecasts-market-estimates-2027/)） | 厂商支出预测，不是岗位 |

最后一行若成立，agent 需求更可能落在**已有软件公司和传统企业的产品团队**，而不只在 AI 创业公司。[推断]

## 哪些可能在 2027–29 表现更好

| 判断 | 对象 | 置信度 | 什么会推翻 |
|---|---|---|---|
| 初级机会较多 | Big Tech、传统企业的软件团队、有校招体系的 SaaS | 中 | 2027 年 8–12 月同公司条目下降 10% 以上 |
| 总需求强、初级少 | AI 基础设施、模型公司 | 中到高 | 初级占比连续两个周期超过 5% |
| 可能打开，但未证实 | AI 应用公司 | 低 | 仍没有稳定的 New Grad 项目 |
| 可迁移能力 | Backend 加 agent 可靠性、评测、权限与成本控制 | 中 | JD 中相关要求下降 |

## 局限

- 快照缺少 Google、Microsoft、Amazon、Meta、Apple、NVIDIA 和多数 Workday 雇主。
- 只有一天，不能说明增长。经验年限取正文第一次出现的数字，约 30% 未写。
- “传统企业”与“国防航天”是手工选的名单，见 [listings.py](../../../tools/cycle-intelligence/listings.py)。
