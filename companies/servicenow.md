# ServiceNow 研究报告

调研日期 2026-12-22｜Company ID `CO-007`｜NYSE: NOW

## 结论

- 三家里与你最匹配。它有专门面向 Master’s 的 AI Engineering 实习，毕业要求只有下限，没有上限。
- 收购 Moveworks 后，招聘中出现一批 agent runtime、harness 和 evaluation 岗位，能直接承接你在 Catalyst 和节点运维中的经验。
- 公司业绩稳健，但市场担心 AI 减少客户的员工席位。对求职的实际影响是 headcount 有不确定性，要避免只押这一家。

## 1. 业务与商业模式

| 指标 | 数值 | 来源 |
|---|---|---|
| Q3 2026 subscription revenue | $3,988M，同比 +21% | [Q3 2026 财报，SEC](https://www.sec.gov/Archives/edgar/data/0001373715/000137371526000095/erq3fy262.htm) |
| cRPO | $13.65B，+20.5% | 同上 |
| 全年 subscription revenue 指引 | $15,780M–15,790M | 同上 |
| 2026 AI ACV 目标 | 从 $1B 上调到 $1.7B | 同上 |
| ACV 超过 $5M 的客户 | 680 家，约 +23% | 同上 |
| 续约率（2025） | 98% | [Q4 2025 Fact Sheet](https://s205.q4cdn.com/916135447/files/doc_downloads/fact-sheet/q4-fact-sheet.pdf) |

**核心业务**：把 IT、客服、HR、安全和资产管理等跨部门流程放在同一平台执行，绝大多数收入来自订阅。

**客户为什么付费 [推断]**：买的是可审计的流程执行。工单、权限、审批和系统记录在同一处，替换成本很高。

**收费方式**：订阅为主，部分 AI 和数据产品对超出额度的用量收费。[事实，[FY2025 10-K](https://www.sec.gov/Archives/edgar/data/1373715/000137371526000007/now-20251231.htm)] CFO 在 2026-12-09 表示约一半净新增 ACV 来自非席位定价。[第三方转述，[TIKR](https://www.tikr.com/blog/servicenow-says-half-of-our-net-new-acv-is-no-longer-seat-based-thats-its-answer-to-ai-shrinking-headcount)]

**竞争者**：10-K 点名 Microsoft、Oracle、SAP、Salesforce、Workday，以及 AI 平台和企业自建方案。

**竞争优势 [推断]**：流程和权限数据、98% 续约率、大企业关系。AI 初创公司可以更快做出 agent，但要取得对生产系统的写权限和审计信任更难。

**AI 的影响**
- 促进：AI ACV 目标两次上调，agent 生产环境用量年初至今同比超过 13 倍。[公司自报]
- 威胁：客户员工减少会压缩席位收入；Microsoft 和模型厂商可能掌握 agent 入口。股价在 2026 年 12 月初跌到 52 周低点。[第三方，TIKR]

**未来 2–3 年 [预测]**：关键看用量收入能否补上席位压力，以及 Armis、Veza 和 Moveworks 的整合。2026 年前九个月用于并购的现金为 $9,167M。[事实，财报]

## 2. 产品与工程

详见 [ServiceNow agent 平台](../products/servicenow-agent-platform.md)。

## 3. 招聘

| 岗位 | 状态 | 毕业窗口 |
|---|---|---|
| AI Engineering SWE Intern, Masters `JOB-NOW-001` | Open | 不早于 May 2028 |
| AI Engineering Assoc SWE Intern, Bachelors `JOB-NOW-002` | Open | 不早于 May 2028 |
| Security SWE Intern, Kirkland `JOB-NOW-004` | Open | 不早于 Dec 2027 |
| AI Security Engineer Intern `JOB-NOW-005` | Open | Dec 2027 或之后 |
| SWE Graduate AI/ML, Moveworks `JOB-NOW-006` | Closed | Aug 2027 或更早 |
| Core Infrastructure New Grad, Moveworks `JOB-NOW-007` | Closed | Unknown |
| SWE Agentic Systems, 0–2+ 年 `JOB-NOW-008` | Open | 不适用 |
| UTG SWE Intern 2026 `JOB-NOW-003` | Closed | Dec 2026 或之后 |

完整字段见 [JD 档案](../sources/jd-archive-2026-12.md)。

**时间线**：Masters 实习约在 2026-10-13 首次出现（第三方页面 10-14 抓取时显示“5 小时前”），官网迁移后页面日期变成 10-29。12 月 22 日仍可申请。上一周期据第三方称 8 月初开放，两年并不一致。

**一年之间的变化**：2026 实习把 AI 列为加分项，2027 版本把“用 AI 参与工作并审查 AI 代码”写进最低要求或核心职责。

**正式岗关键词**：抽取 92 份美国工程岗位，78 份提到 reliability、latency 或 performance，61 份提到 agents，59 份提到 observability 或 on-call，49 份提到 Python，33 份提到 evaluation。这里含同类岗位的重复发布，适合看方向，不适合当精确市场份额。

**国际学生**：核心实习 JD 未写 Sponsorship。要逐岗检查，因为 Federal 岗位和 2026 年 Orlando 的 Technical AI Architect Intern 明确写了不提供雇主 Sponsorship。[事实] FY2025 有 906 份 certified H-1B LCA，FY2026 有 656 份。[第三方整理，[Careery](https://careery.pro/h1b-sponsors/servicenow-inc)]

**学历细节**：一个 Assoc Software Engineer 岗位（JBR0003610）写明最高学历不超过 Bachelor’s。有 Master’s 后应投 Software Engineer 级别。

## 4. 对你的匹配度

| 维度 | 判断 |
|---|---|
| 有利 | 电信政务 Dify 流程与企业流程场景接近；Java 会话状态；流式事件排查；Catalyst 的拒答评测 |
| 不利 | 缺少有真实流量的后端服务；cloud、CI/CD 和监控证据不足；LLM 生成代码的掌握程度需要证明 |
| 策略 | 作为第一主目标，围绕 durable agent runtime 和 abstention evaluation 准备 |

## 缺失信息

实习转正率、面试各轮通过率、团队匹配规则和 Sponsorship 官方政策均为 Unknown。
