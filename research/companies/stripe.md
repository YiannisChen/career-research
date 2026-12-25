# Stripe

调研日期 2026-12-22 ｜ 非上市

> 开发者友好的支付与财务基础设施。适合学幂等、账本和对账。

## 1. 商业模式与客户

- 2025 年处理支付额 $1.9T，同比 34%。
- **怎么赚钱**：按交易抽成，加上账单、税务、反欺诈、发卡等软件和服务收费。
- **谁用，谁付费**：开发者接入，商家付费。买的是更高的支付成功率、更少的合规和对账工作。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| 支付核心 | 重复扣款和状态不一致会直接造成损失 | 幂等、账本、与银行网络的异步对账 |
| Radar | 欺诈手法不断变化，误拦会损失收入 | 实时打分、反馈延迟、定制模型；2026 年扩展到注册与 token 滥用 [[Stripe](https://stripe.com/blog/everything-we-announced-at-sessions-2026)] |
| Agentic Commerce Suite | agent 代替用户下单时，商家无法判断授权 | 身份、授权范围、支付凭证 [同上] |
| 支付基础模型 | 单一场景模型信号不足 | 用交易序列学习通用表示 [JD] |
| Link、Privy | 结账流失和钱包接入困难 | 凭证安全、硬件隔离 |

## 3. 壁垒、竞争与公司规模

- **壁垒**：开发者体验、交易网络数据、牌照与银行关系。
- **竞争**：Adyen、PayPal、Checkout.com、Square；agent 支付有 Coinbase x402 和卡组织方案。
- **规模差异**：全球合规和风控数据需要规模，创业公司更适合特定行业的支付流程。

## 4. 招聘方式与团队问题

- 夏季 SWE 为 **General Hiring**，过往实习项目包含支付基础模型异常检测。
- 硕士 MLE 实习按方向招聘，涉及反欺诈、支付基础模型和 Stripe Assistant。
- 有经验岗位写明最后阶段才做团队匹配。

## 5. 哪些能力更耐久

- **更可能保持高门槛**：金额正确性、幂等与对账、实时风控、API 长期兼容。
- **更容易被自动化**：基础集成代码、文档示例、简单后台页面。

## 6. 还不清楚的

实习夏季岗位的年份未写明；基础模型对成功率的独立证据。

## 7. 岗位样本

<!-- jobs:Stripe -->
实习样本 2 份（按技术方向招聘 1，集中招聘后匹配团队 1）；New Grad 1 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-STRIP-001 | [Master's Machine Learning Engineer, Intern](https://stripe.com/jobs/search?gh_jid=8333074) | Stripe Applied ML | 反欺诈、支付基础模型与 Stripe Assistant | MS/PhD | Winter 2027 | Open |
| JOB-STRIP-002 | [Software Engineer, Intern (Summer)](https://stripe.com/jobs/search?gh_jid=8128745) | Stripe 工程团队 | 支付与金融基础设施，过往项目含支付基础模型异常检测 | BS/MS | Unknown | Open |
<!-- /jobs -->
