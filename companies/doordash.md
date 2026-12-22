# DoorDash

调研日期 2026-12-22 ｜ CO-030 ｜ DASH

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026 Q3 营收 $4.616B，同比 34%，营业利润 $0.442B。[事实，[SEC](../sources/sec-financials.md)] 增速包含 2025 年 10 月完成的 Deliveroo 收购。
- **怎么赚钱**：商家佣金、消费者配送与服务费、会员费、广告。公司称广告业务在 2024 年年化收入已超过 $1B。
- **谁用，谁付费**：消费者为便利付费，商家为订单和配送能力付费，广告主为店内曝光付费。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| 派单与履约 | 餐厅、骑手和消费者三方时间都不确定 | 实时预测、组合优化、异常补偿 |
| Ask DoorDash | 自然语言找餐和购物 | 网关、编排器和领域 agent 分层，共用 MCP 工具层，用模拟对话做评测 [[InfoQ](https://infoq.com/news/2026/07/doordash-ai-ask-assistant/)、[工程博客](https://careersatdoordash.com/blog/category/engineering/)] |
| Labs | 短途配送成本高 | 机器人感知、自动驾驶平台、无人机云 [JD] |
| 平台整合 | DoorDash、Wolt、Deliveroo 技术栈重复 | 统一市场平台并保持各国业务连续 [第三方转述公司计划] |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：城市级订单密度、骑手供给、商家关系。密度让配送更快、更便宜。
- **竞争**：Uber Eats、Instacart；欧洲有 Just Eat Takeaway、Delivery Hero。第三方估算美国份额约 57% 到 67%，口径不一致。
- **规模差异 [推断]**：新公司很难补齐三边供给，更适合做商家软件。

## 4. 招聘方式与团队问题

- 通用 SWE 为 **General Hiring**；ML 硕士岗与 Labs 为 **Team-Specific**，Labs 写明感知、自动驾驶平台、Air Cloud。
- SWE 与 Labs 两份 JD 提到可以使用 F-1 CPT，是样本中仅有的明确写法。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：实时预测与优化、市场机制实验、物理世界的异常处理、agent 模拟评测。
- **更容易被自动化**：菜单录入、常规商家后台、基础客服。

## 6. 未核实

Labs 商业化进度；ML 实习的具体业务线。

## 7. 岗位样本

<!-- jobs:DoorDash -->
实习样本 3 份（具体团队或产品 2，集中招聘后匹配团队 1）；New Grad 1 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-DOORD-002 | [Machine Learning Intern (Masters) - Summer 2027](https://job-boards.greenhouse.io/doordashusa/jobs/8204111) | DoorDash ML | 三边市场的 ML 模型与研究 | MS/PhD | Summer 2027 | Open |
| JOB-DOORD-003 | [Software Engineer, Intern - Labs (Summer 2027)](https://job-boards.greenhouse.io/doordashusa/jobs/8263774) | DoorDash Labs：Perception、Autonomy Platform、Air Cloud | 配送机器人感知、自动驾驶平台与无人机云 | BS/MS | Summer 2027 | Open |
| JOB-DOORD-004 | [Software Engineer, Intern (Summer 2027) - US](https://job-boards.greenhouse.io/doordashusa/jobs/8171041) | DoorDash 产品工程 | 面向商家、骑手和消费者的产品与后端 | BS/MS | Summer 2027 | Open |
<!-- /jobs -->
