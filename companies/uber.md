# Uber

调研日期 2026-12-22 ｜ CO-031 ｜ UBER

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026 Q3 营收 $14.77B，同比 9.6%。[事实，[SEC](../sources/sec-financials.md)]
- **怎么赚钱**：出行与外卖抽成、货运、广告、会员。
- **谁付费**：乘客和消费者为到达速度付费，商家为订单付费，广告主为展示付费。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| 匹配与定价 | 供需随时空快速变化 | 实时预测、均衡、公平与抗操纵 |
| AI 开发平台 | 数千名工程师使用 agent，需要统一治理 | 模型网关、MCP 网关、后台 agent 与代码审查分层；公司称网关每天处理超过 1 亿次模型请求 [[Uber](https://www.uber.com/blog/efficient-software-factory/)、[Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/how-uber-uses-ai-for-development?open=false)] |
| 自动驾驶接入 | 自有供给与第三方车队并存 | 调度接口、远程协助、车队利用率 |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：双边网络、全球运营、支付与合规能力。
- **竞争**：Lyft、DoorDash、Waymo、Bolt、滴滴。Waymo 同时是伙伴和竞争者。
- **规模差异 [推断]**：大公司掌握需求入口，自动驾驶公司掌握供给成本，谁占利润仍未确定。

## 4. 招聘方式与团队问题

- 仅取得 PhD SWE 实习，按方向招聘：应用 GenAI、容量优化、云安全。本科岗位列表无法访问，不能据此推断。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：大规模实时系统、市场优化、平台治理。
- **更容易被自动化**：常规代码审查意见、迁移改造、文档。

## 6. 未核实

本科 SWE 岗位；自动驾驶合作的分成方式。

## 7. 岗位样本

<!-- jobs:Uber -->
实习样本 1 份（按技术方向招聘 1）；New Grad 0 份；有经验岗位对照样本 0 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-UBER-001 | [Software Engineering Intern (PhD)](https://iaziqy.fa.ocs.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/job/306243) | Uber 工程（PhD） | 应用 GenAI、容量优化与云安全 | PhD | Unknown | Open |
<!-- /jobs -->
