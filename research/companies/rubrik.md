# Rubrik

调研日期 2026-12-22 ｜ CO-023 ｜ RBRK

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 最近季度营收 $0.462B，同比 31.8%。[事实，[SEC](../sources/sec-financials.md)]
- **怎么赚钱**：数据保护与恢复的订阅。
- **谁用，谁付费**：备份与安全团队使用，CIO 与 CISO 付费。买的是勒索软件攻击后能确认干净数据并快速恢复。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| 不可变备份与恢复 | 攻击者会同时破坏备份 | 只追加存储、增量快照、海量数据恢复速度 |
| SaaS 与云数据保护 | 数据分散在 Microsoft 365、云数据库中 | API 限流、一致快照、权限恢复 [JD：SaaS Data Protection] |
| Agent Cloud 与 Agent Rewind | agent 误操作会修改生产数据 | 记录 agent 行为、关联到数据变更，再撤销 [[SiliconANGLE](https://siliconangle.com/2026/06/09/rubrik-brings-agent-cloud-claude-launches-rubrik-ai-automate-recovery/)、[公司](https://www.businesswire.com/news/home/20250812418116/en/Rubrik-Unveils-Agent-Rewind-For-When-AI-Agents-Go-Awry)] |
| 编排式应用恢复 | 恢复数据不等于恢复业务 | 依赖顺序、演练和验证 [JD] |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：企业信任、对各类数据源的适配、恢复过程的可靠性记录。
- **竞争**：Cohesity、Commvault、Veeam、云厂商原生备份。
- **规模差异 [推断]**：恢复产品需要长期验证，大客户偏向成熟厂商；创业公司更可能从 agent 审计切入。

## 4. 招聘方式与团队问题

- 2027 夏季 SWE 实习为 **General Hiring**，覆盖数据安全产品、内部工具和 ML 功能。
- Product Platform Security 岗位写明适合应届和早期工程师，工作是加密、证书、访问控制和平台加固。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：存储与恢复正确性、权限模型、可撤销的 agent 操作。
- **更容易被自动化**：常规连接器样板、报表、基础脚本。

## 6. 未核实

Agent Rewind 的客户使用数据；实习团队分配。

## 7. 岗位样本

<!-- jobs:Rubrik -->
实习样本 1 份（集中招聘后匹配团队 1）；New Grad 0 份；有经验岗位对照样本 9 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-RUBRI-001 | [Software Engineering Intern, Summer 2027](https://www.rubrik.com/company/careers/departments/job.8187334?gh_jid=8187334) | Rubrik 工程团队 | 数据安全产品、内部工具与 ML 功能 | BS/MS/PhD | Summer 2027 | Open |
<!-- /jobs -->
