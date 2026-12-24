# Ramp

调研日期 2026-12-22 ｜ CO-027 ｜ 非上市

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026-12-16 宣布以 $78B 估值融资 $3B，企业客户约 10 万家。[事实，[Citybiz](https://www.citybiz.co/article/947584/ramp-raises-3-billion-at-78-billion-valuation/)]
- **怎么赚钱**：企业卡交易分成、软件订阅、付款与资金管理。
- **谁用，谁付费**：员工和财务团队使用，CFO 决策。买的是费用自动审核、更快关账和支出控制。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| 卡与支付后端 | 授权必须实时且准确 | 规则判断、外部网络延迟、账务一致 |
| 财务自动化 | 收据、发票和科目匹配靠人工 | 文档理解、规则与模型混合、可审计 |
| 承保与反欺诈 | 企业信用数据不完整 | 流动资金信号、模型监控 [JD：Applied Scientist] |
| Inspect 编码 agent | 工程师需要完整环境验证改动 | 用 Modal 沙箱和定时快照提供接近真实的开发环境，再由 agent 自测 [[Ramp](https://ramp.com/blog/introducing-inspect)、[Modal](https://modal.com/blog/how-ramp-built-a-full-context-background-coding-agent-on-modal)] |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：产品速度、财务数据、嵌入审批与会计流程。
- **竞争**：Brex、American Express、SAP Concur、Navan、Bill.com。
- **规模差异 [推断]**：银行有资金成本和品牌优势，Ramp 的优势是软件体验和自动化。

## 4. 招聘方式与团队问题

- 前端、后端、Android 按方向招聘；Applied Scientist 为 **Team-Specific**。
- Inspect 占合并 PR 的比例在不同来源中为 30% 到 75%，口径和日期不同，不应引用单一数字。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：资金与账务一致性、风险判断、agent 代码的验证环境。
- **更容易被自动化**：收据录入、规则报表、简单内部工具。

## 6. 未核实

夏季岗位年份；承保损失率；各产品收入占比。

## 7. 岗位样本

<!-- jobs:Ramp -->
实习样本 4 份（按技术方向招聘 3，具体团队或产品 1）；New Grad 0 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-RAMP-001 | [Applied Scientist Intern](https://jobs.ashbyhq.com/ramp/b39ceb08-a0a7-4f8b-a760-2fb88e209956) | Ramp 应用科学 | 信贷承保、反欺诈与支出管理模型 | BS/MS/PhD | Unknown | Open |
| JOB-RAMP-002 | [Software Engineering Intern, Frontend](https://jobs.ashbyhq.com/ramp/a13ae586-f4cb-4385-8822-c42b9b54ed74) | Ramp 前端 | 企业财务界面，TypeScript、React | BS/MS/PhD | Unknown | Open |
| JOB-RAMP-003 | [Software Engineering Intern, Backend](https://jobs.ashbyhq.com/ramp/acf6b28d-767f-483f-8ff2-114620cd7e04) | Ramp 后端 | 支付、账务等后端系统 | BS/MS/PhD | Unknown | Open |
| JOB-RAMP-004 | [Software Engineering Intern, Android](https://jobs.ashbyhq.com/ramp/fcf118cc-521a-4a62-9d13-945e5b6e3cb8) | Ramp Android | Android 应用 | BS/MS/PhD | Unknown | Open |
<!-- /jobs -->
