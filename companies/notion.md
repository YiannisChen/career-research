# Notion

调研日期 2026-12-22 ｜ CO-036 ｜ 非上市

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 年化收入估计相差较大：约 $600M 与 $865M，日期和口径不同。[第三方，[Sacra](https://sacra.com/research/notion-at-865m-year-growing-82-yoy/)]
- **怎么赚钱**：席位订阅，自动化与 agent 使用额度收费。
- **谁用，谁付费**：知识工作者使用，团队与 IT 付费。买的是文档、数据库和流程放在一处。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| Block 数据模型 | 页面内容灵活但读取关系复杂 | Postgres 分片，从 32 个实例扩展到 96 个 |
| 数据湖 | 分析负载拖累业务库 | CDC、Kafka、Hudi 与对象存储 [[Notion](https://www.notion.com/blog/building-and-scaling-notions-data-lake)] |
| 向量检索 | 全体用户内容的 embedding 成本高 | 更换底层存储并重做索引流程，公司称规模增长 10 倍、成本下降约 90% [[Notion](https://www.notion.com/blog/two-years-of-vector-search-at-notion)] |
| Agent 架构 | 工具增多后，单个提示词难以维护 | 模块化子 agent，按需加载工具 [[VentureBeat](https://venturebeat.com/technology/to-scale-agentic-ai-notion-tore-down-its-tech-stack-and-started-fresh)] |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：团队知识存量、灵活的数据结构和模板社区。
- **竞争**：Microsoft Loop 与 Copilot、Google Workspace、Confluence、Coda、Glean。
- **规模差异 [推断]**：大平台占据文档和身份入口，Notion 靠统一体验竞争。

## 4. 招聘方式与团队问题

- 2 份为 **General Hiring**，3 份为 **Team-Specific**：增长与引导、iOS 平台、Mobile。
- 夏季 JD 写明新功能以 AI 优先，实习以全栈产品开发为主。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：权限感知检索、数据分片、协作一致性、agent 工具边界。
- **更容易被自动化**：模板制作、普通页面、简单自动化。

## 6. 未核实

真实年化收入；agent 任务成功率。

## 7. 岗位样本

<!-- jobs:Notion -->
实习样本 5 份（具体团队或产品 3，集中招聘后匹配团队 2）；New Grad 3 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-NOTIO-004 | [Software Engineer Intern (Summer 2027)](https://jobs.ashbyhq.com/notion/3fba1c39-c5cb-47d7-9ad2-1cec4d7e9d0c) | Notion 产品工程 | 全栈开发，新功能以 AI 优先 | BS/MS | Summer 2027 | Open |
| JOB-NOTIO-005 | [Software Engineering Intern, Full Stack (Summer 2027)](https://jobs.ashbyhq.com/notion/43ffba97-b64a-4c6a-ac13-c803253c9413) | Notion 增长与引导 | 模板、Agent 与连接的发现，注册与上手流程 | BS/MS | Summer 2027 | Open |
| JOB-NOTIO-006 | [Software Engineering Intern, iOS (Summer 2027)](https://jobs.ashbyhq.com/notion/27090d0f-07d3-419b-adaa-837b5e22f947) | Notion iOS 平台 | 移动端架构、测试、可观测性与 CI 提速 | BS/MS | Summer 2027 | Open |
| JOB-NOTIO-007 | [Software Engineer Intern, Mobile (Winter 2027)](https://web.archive.org/web/20261110134612/https://jobs.ashbyhq.com/notion/2b587e66-deac-421a-a824-9415ba78b5a7) | Notion Mobile | Android 与 iOS 功能 | BS/MS | Winter 2027 | Closed |
| JOB-NOTIO-008 | [Software Engineer Intern (Winter 2027)](https://web.archive.org/web/20261026121125/https://jobs.ashbyhq.com/notion/e66c6658-9e65-4c58-8db2-844628b6e8f8) | Notion 产品工程（冬季） | 同夏季版 | BS/MS | Winter 2027 | Closed |
<!-- /jobs -->
