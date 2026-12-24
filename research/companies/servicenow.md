# ServiceNow 研究报告

> 第一批研究记录（2026-12-22，22 份 JD）。文中的匹配度、优先级和准备建议已由[主文档](../../docs/01-career-positioning.md)取代，其余事实与来源仍可引用。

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

---

# Phase 1B 补充：业务到工程需求的反向研究

更新 2026-12-22。商业数据见第 1 节，运行时与评测见 [产品页](../products/servicenow-agent-platform.md)。最近季度总营收 $4.11B，同比 20.5%。[[SEC](../sources/sec-financials.md)]

## A. 谁使用，谁付费，解决什么问题

| 产品线 | 使用者 | 付费者 | 解决的问题 |
|---|---|---|---|
| ITSM、ITOM | IT 服务台和运维 | CIO | 工单、变更和资产分散，故障处理没有统一记录 |
| 安全与风险 | 安全运营、合规 | CISO | 漏洞和风险事件无法落到责任人 |
| HR、客服工作流 | 员工、客服 | 业务部门负责人 | 跨部门流程靠邮件和人工转交 |
| Now Assist、AI Control Tower | 全体员工、AI 治理团队 | CIO | agent 数量增长后，缺少权限、成本和行为的统一管理 |

客户买的是能执行并留下审计记录的流程，数据库和界面只是载体。agent 能否安全地修改生产记录，因此比回答是否流畅更重要。[推断]

## B. 核心架构与工程难点

1. **单一数据模型加每客户独立实例。** 好处是隔离和合规，代价是海量实例的升级、备份和容量管理。[推断]
2. **RaptorDB。** 目标是同一份数据同时承担事务和分析。公司给出的提速倍数来自自家场景，[内部案例](https://www.servicenow.com/in/customers/now-on-now-raptordb.html)。没有找到存储引擎层面的公开资料。
3. **Workflow Data Fabric。** 对外部数据仓库做零拷贝访问，难点转为远端延迟、权限映射和结果一致性。[推断；产品范围见 [Avasant](https://avasant.com/report/servicenow-knowledge-2026-navigating-the-shift-to-autonomous-enterprise-ai/)]
4. **长时间运行的 agent。** Moveworks 团队的 JD 写明 lease、checkpoint、消息顺序和持久化状态机。这是本次样本里描述得最具体的 agent 运行时岗位。[事实]

## C. 壁垒、竞争与公司规模

| 维度 | 判断 |
|---|---|
| 壁垒来源 | 客户关系和流程沉淀最强，其次是配置数据（CMDB）和合作伙伴渠道。底层模型不是壁垒。[推断] |
| 直接竞争 | 10-K 点名 Microsoft、Oracle、SAP、Salesforce、Workday |
| 替代方案 | Atlassian Jira Service Management；企业用通用 agent 直接连各系统 |
| 大公司的优势 | 审计、权限、合规认证和既有合同 |
| 创业公司的优势 | 没有历史界面和席位定价的负担。收购 Moveworks 说明这部分能力公司选择了买入 [推断] |

## D. 招聘信号

- AI Engineering 的本科、硕士岗位属于 **General Hiring**：先按技能面试，再匹配团队。
- 安全软件和 AI 安全两个实习属于 **Team-Specific**，写明 prompt 集成、基础评测、漏洞验证。
- AI Engineering 的实习职责包含监控和生产故障处理，工作不止于写功能。[事实，JD]

## E. 能力的持久性 [推断]

| 更可能保持高门槛 | 更容易被 AI 自动化 |
|---|---|
| 工具执行的幂等、恢复和补偿 | 表单、规则和简单流程配置 |
| 跨系统权限与审计模型 | 常见脚本和集成样板 |
| 有状态环境下的 agent 评测 | 基础工单分类与摘要 |

最后一列对公司本身也是风险：流程配置变便宜，会压缩实施服务的价值。

## F. 仍未确认

RaptorDB 内部设计、AI Engineering 内部的团队清单、agent 用量计费的单价与毛利。

## G. 岗位样本

<!-- jobs:ServiceNow -->
实习样本 5 份（集中招聘后匹配团队 3，具体团队或产品 2）；New Grad 18 份；有经验岗位对照样本 1 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-NOW-001 | [AI Engineering - Software Engineer Internships - Summer 2027 (Masters)](https://careers.servicenow.com/jobs/jbr0002226/ai-engineering-software-engineer-internships-summer-2027-masters/) | ServiceNow AI Engineering | 端到端功能、测试、CI/CD、生产监控与故障处理 | MS | Summer 2027 | Open |
| JOB-NOW-002 | [AI Engineering - Assoc Software Engineer Internships - Summer 2027 (Bachelors)](https://careers.servicenow.com/jobs/jbr0002194/ai-engineering-assoc-software-engineer-internships-summer-2027-bachelors/) | ServiceNow AI Engineering | 同硕士版，指导更多 | BS | Summer 2027 | Open |
| JOB-NOW-003 | [UTG - Software Engineer Internships - Summer 2026](https://builtin.com/job/utg-software-engineer-internships-summer-2026/7055471) | ServiceNow 工程池 | 按面试技能匹配团队 | BS/MS | Summer 2026 | Closed |
| JOB-NOW-004 | [Security Software Engineer Intern](https://careers.servicenow.com/jobs/jbr0002605/security-software-engineer-intern/) | ServiceNow 安全工程 | 功能开发、单元测试、prompt 与 API 集成、基础评测、CI/CD | MS | 2027 | Open |
| JOB-NOW-005 | [AI Security Engineer Intern](https://careers.servicenow.com/jobs/jbr0001816/ai-security-engineer-intern/) | ServiceNow AI 安全 | 安全测试、漏洞验证与修复建议 | MS | 2027 | Open |
<!-- /jobs -->
