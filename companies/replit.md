# Replit

调研日期 2026-12-22 ｜ CO-040 ｜ 非上市

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026 年 3 月融资 $400M，估值 $9B。年化收入估计约 $525M，不同来源有冲突。[第三方，[Sacra](https://sacra.com/research/replit-passes-500m-year/)]
- **怎么赚钱**：订阅加 agent 用量，附带托管与数据库。
- **谁用，谁付费**：非专业开发者、创业者和企业业务团队，为从想法到可运行应用付费。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| Agent | 用户无法判断代码是否正确 | 自动测试、浏览器验证、回滚、长任务恢复 |
| 云端开发环境 | 每位用户都运行不可信代码 | 容器隔离、快照、冷启动、资源滥用 |
| 部署与数据库 | 生成代码不等于可用产品 | 开发与生产数据隔离、密钥管理 |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：编辑、运行、部署一体；用户社区。模型能力由供应商提供，壁垒有限。
- **竞争**：Lovable、Bolt、Cursor、Claude Code、Codex、Vercel v0。
- **规模差异 [推断]**：模型公司可以向上做产品，Replit 必须靠运行环境和易用性留住用户。

## 4. 招聘方式与团队问题

- 夏季与冬季均为 **General Hiring**，覆盖 AI 开发环境、协作和云基础设施，现已关闭。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：安全沙箱、自动验证、可恢复的长任务。
- **更容易被自动化**：普通应用脚手架、简单页面。产品本身正在自动化这类工作。

## 6. 未核实

留存率、模型成本占比、企业收入。

## 7. 岗位样本

<!-- jobs:Replit -->
实习样本 2 份（集中招聘后匹配团队 2）；New Grad 0 份；有经验岗位对照样本 0 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-REPLI-001 | [Software Engineering Intern – Winter 2027](https://web.archive.org/web/20261013054046/https://jobs.ashbyhq.com/replit/7c3c9d29-cec2-4367-8564-eadaed165aea) | Replit 工程团队（冬季） | AI 开发环境、协作与云基础设施 | BS/MS/PhD | Winter 2027 | Closed |
| JOB-REPLI-002 | [Software Engineering Intern (Summer 2027)](https://peerlist.io/company/replit/careers/software-engineering-intern-summer-2027/jobhkkdraj77odg9l3lampd67pg9l8) | Replit 工程团队 | 同上 | BS/MS/PhD | Summer 2027 | Closed |
<!-- /jobs -->
