# Salesforce

调研日期 2026-12-22 ｜ CO-009 ｜ CRM

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- FY27 Q3 营收 $11.63B，同比 13.4%；12 个月内待确认收入（cRPO）$33.6B。[事实，[SEC](../sources/sec-financials.md)；cRPO 为公司口径]
- **怎么赚钱**：CRM 席位订阅，加上 Agentforce 与 Data 360 的用量收费。
- **谁用，谁付费**：销售、客服和市场人员使用，业务负责人与 CIO 付费，换取客户记录统一和流程可管理。
- 定价同时保留多种方式，反映席位收入与 agent 结果收费之间的冲突。[第三方，[SaaStr](https://www.saastr.com/salesforce-now-has-3-pricing-models-for-agentforce-and-maybe-right-now-thats-the-way-to-do-it)]

## 2. 产品与架构

| 系统 | 解决的问题 | 工程难点 |
|---|---|---|
| Atlas 推理引擎、Agent Script | 纯模型决策不稳定 | 事件驱动、图式工作流，把确定规则与模型推理混合 [[公司](https://investor.salesforce.com/news/news-details/2025/Welcome-to-the-Agentic-Enterprise-With-Agentforce-360-Salesforce-Elevates-Human-Potential-in-the-Age-of-AI/default.aspx)] |
| Data 360 | 客户数据分散在多个仓库 | 零拷贝访问、身份合并、实时分群；公司称本季处理 177 万亿条记录 |
| 多租户平台 | 数十万客户共用平台并各自定制 | 元数据驱动、租户隔离、兼容升级 |
| GovCloud | 政府高合规环境 | 隔离部署与受限运维 |

## 3. 壁垒与竞争

- **壁垒 [推断]**：客户关系、客户数据、AppExchange 与实施伙伴渠道。
- **竞争**：Microsoft Dynamics、HubSpot、ServiceNow；客服 agent 领域有 Sierra、Decagon。有第三方页面称公司已于 2026 年 9 月收购 Fin（原 Intercom），本轮未取得官方公告，**未核实**。
- **规模差异 [推断]**：大公司拥有记录系统和权限，创业公司能直接按解决结果收费，没有席位收入可损失。

## 4. 招聘与团队问题

- 通用 SWE 实习为 **General Hiring**；GovCloud 要求公民身份；AI Research 与 Incubator 为 **Team-Specific**。
- AI Labs 把产品工程、研究、产品和客户方向放在同一申请里，客户方向不属于本研究范围。
- AI Research Incubator 的工作是把研究变为客户原型，介于研究和产品之间。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：多租户平台、数据权限、确定性流程与模型混合执行、评测。
- **更容易被自动化**：表单配置、简单 Apex 与集成代码、报表。

## 6. 未核实

Agentforce 的真实解决率；实习团队匹配流程；BS 与 MS 要求在不同页面冲突。

## 7. 岗位样本

<!-- jobs:Salesforce -->
实习样本 5 份（具体团队或产品 3，按技术方向招聘 1，集中招聘后匹配团队 1）；New Grad 0 份；有经验岗位对照样本 0 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-CRM-001 | [AI Labs Summer Internship, Emerging Talent](https://salesforce.wd12.myworkdayjobs.com/External_Career_Site/job/California---San-Francisco/AI-Labs-Summer-Internship--Emerging-Talent_JR366248) | Salesforce AI Labs 四个方向 | 产品工程、研究、产品与客户方向，构建 Agent 产品 | BS/MS | Unknown | Open |
| JOB-CRM-002 | [Summer 2027 Intern - AI Research](https://salesforce.wd12.myworkdayjobs.com/External_Career_Site/job/California---Palo-Alto/Summer-2027-Intern---AI-Research_JR365111-1) | Salesforce AI Research | 研究方向探索与客户验证 | MS/PhD | Summer 2027 | Open |
| JOB-CRM-003 | [Summer 2027 Intern - AI Research Incubator](https://salesforce.wd12.myworkdayjobs.com/External_Career_Site/job/California---Palo-Alto/Summer-2027-Intern---AI-Foundry-Incubation_JR366655) | Salesforce AI 研究孵化 | 把研究变成客户原型 | MS | Summer 2027 | Open |
| JOB-CRM-004 | [Summer 2027 Intern - Software Engineer (Security/Government)](https://salesforce.wd12.myworkdayjobs.com/External_Career_Site/job/California---San-Francisco/Summer-2027-Intern---Software-Engineer--Security-Government-_JR364911-1) | GovCloud 开发平台 | 高合规环境的分布式系统，要求公民身份 | Unknown | Summer 2027 | Open |
| JOB-CRM-005 | [Summer 2027 Intern - Software Engineer](https://salesforce.wd12.myworkdayjobs.com/External_Career_Site/job/California---San-Francisco/Summer-2027-Intern---Software-Engineer_JR340771-1) | Salesforce 工程团队 | 平台与 Agent 相关功能 | BS/MS | Summer 2027 | Open |
<!-- /jobs -->
