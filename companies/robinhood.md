# Robinhood

调研日期 2026-12-22 ｜ CO-029 ｜ HOOD

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026 Q3 营收 $1.424B，同比 11.8%。期权 $399M，事件合约 $173M，加密收入下降 55%。[事实，[SEC](../sources/sec-financials.md)；[FinanceFeeds](https://financefeeds.com/robinhood-q3-revenue-nears-estimates-as-prediction-markets-surge-and-crypto-revenue-falls-55/)]
- **怎么赚钱**：订单流付款、净利息、订阅和事件合约费用。
- **谁付费**：散户使用，做市商为订单流付费，订阅用户直接付费。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| 交易系统 | 开盘与热点事件流量突增 | 低延迟、订单状态一致、容量规划 |
| Agentic Trading | 现有交易界面不是为 agent 设计 | MCP 接口、个人 agent、额度与风险护栏 [JD] |
| AI 基础设施 | 多团队重复建设 ML 流程 | 特征、训练、服务和 LLM 网关统一 [JD] |
| 移动端 | 主要入口是手机 | 实时行情、启动速度、发布安全 |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：用户基数、移动体验、牌照与多产品账户。
- **竞争**：Schwab、Fidelity、Webull、Coinbase、Kalshi。
- **规模差异 [推断]**：大型券商资产更多，Robinhood 产品迭代更快；新公司受牌照和清算限制。

## 4. 招聘方式与团队问题

- 仅取得 iOS 实习，**Team-Specific**，从设计到上线移动端功能。后端等历史页面没有存档正文。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：订单与资金正确性、突发容量、agent 操作护栏。
- **更容易被自动化**：标准移动界面、营销页面、常规客服。

## 6. 未核实

后端与 ML 实习要求；agent 交易的监管边界和使用量。

## 7. 岗位样本

<!-- jobs:Robinhood -->
实习样本 2 份（具体团队或产品 2）；New Grad 0 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-ROBIN-001 | [Software Engineering Intern, iOS (Summer 2027)](https://boards.greenhouse.io/robinhood/jobs/8417735?t=gh_src=&gh_jid=8417735) | Robinhood iOS | 从设计到上线的移动端功能 | 在读，学位未限定 | Summer 2027 | Open |
| JOB-ROBIN-002 | [Enterprise Security Intern (Summer 2027)](https://www.linkedin.com/jobs/view/4494822747/) | Enterprise Security | 身份与终端安全、安全 agent 与审计证据自动化 | MS | Summer 2027 | Open |
<!-- /jobs -->
