# Harvey

调研日期 2026-12-22 ｜ 非上市

> 面向律所和法务的 AI 工作台。难点是长文档引用准确和客户之间的信息隔离。

## 1. 商业模式与客户

- 年度经常性收入约 $300M（2026 年 5 月，第三方），3 月估值 $11B。更高估值的报道未确认（第三方：[Sacra](https://sacra.com/research/harvey-at-195m-arr/)）。
- **怎么赚钱**：按律师席位订阅，向企业法务扩展。
- **谁用，谁付费**：律师使用，律所合伙人和法务部门付费。买的是合同审阅、研究和起草效率，以及保密。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| AI 平台 | 不同法律任务适合不同模型 | 模型路由与统一评测框架 [JD] |
| 文档处理 | 合同长、版本多，引用必须准确 | 引用核对、跨文档推理、Word 插件 [JD：OfficeJS] |
| Postgres 可靠性 | 多区域客户数据隔离 | 锁、复制延迟、连接管理 [JD] |
| 权限与隔离 | 律师事务所客户之间存在利益冲突 | 信息隔离墙、审计 |

## 3. 壁垒、竞争与公司规模

- **壁垒**：头部律所关系、专业评测、工作流集成。
- **竞争**：Legora（估值约 $5.6B）、Thomson Reuters CoCounsel、LexisNexis、通用 AI 助手。
- **规模差异**：传统法律数据公司拥有内容版权，创业公司产品更新更快。

## 4. 招聘方式与团队问题

- 两份 SWE 实习均为 **General Hiring**。2027 版明确要求对 AI 生成代码的质量负责，现已关闭。

## 5. 哪些能力更耐久

- **更可能保持高门槛**：可核查的引用、专业评测、数据隔离。
- **更容易被自动化**：模板合同、普通摘要、简单检索。

## 6. 还不清楚的

续约率、单位推理成本、实习团队划分。

## 7. 岗位样本

<!-- jobs:Harvey -->
实习样本 2 份（集中招聘后匹配团队 2）；New Grad 0 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-HARVE-001 | [Software Engineering Intern (Summer 2027)](https://web.archive.org/web/20261002233106/https://jobs.ashbyhq.com/harvey/06d64648-b84b-48ae-94a2-d9c06dfdcb5d) | Harvey 工程团队 | 法律 AI 平台功能，要求对 AI 生成代码的质量负责 | BS/MS | Summer 2027 | Closed |
| JOB-HARVE-002 | [Software Engineering Intern (Summer 2026)](https://builtin.com/job/software-engineering-intern-summer-2026/8362977) | Harvey 工程团队（上一周期） | 法律 AI 平台功能 | BS | Summer 2026 | Closed |
<!-- /jobs -->
