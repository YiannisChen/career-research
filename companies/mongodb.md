# MongoDB

调研日期 2026-12-22 ｜ CO-020 ｜ MDB

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 最近季度营收 $0.782B，同比 24.4%；Atlas $605M，同比 29%。[事实，[SEC](../sources/sec-financials.md)；Atlas 为公司口径]
- **怎么赚钱**：Atlas 云数据库按用量收费，自管版本按订阅收费。
- **谁用，谁付费**：应用开发者选型，工程部门付费。买的是灵活的数据模型、托管运维和跨云部署。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| Atlas | 自管数据库的高可用和升级成本高 | 三大云之上的集群编排、故障切换、备份与多租户安全 [JD：Atlas Clusters] |
| Vector Search 与 Voyage AI | 应用数据与向量库分离，需要同步 | 自动生成 embedding，数据更新后保持索引一致 [[MongoDB](https://mongodb.com/company/blog/product-release-announcements/unlocking-ai-search-introducing-automated-embedding-in-mongodb-vector-search)] |
| Atlas Agent Engine | agent 需要可靠的状态与记忆 | 高并发分布式计算与数据层结合 [JD] |
| 存储层服务 | 计算和存储无法独立扩展 | 日志、快照、共享存储 [JD：Storage Layer Services] |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：开发者习惯、文档模型的应用代码依赖、Atlas 运维经验。
- **竞争**：托管 Postgres、DynamoDB、Cosmos DB、Firestore。Postgres 支持 JSON 和向量，是最常见的替代。
- **规模差异 [推断]**：云厂商能捆绑销售，MongoDB 的优势是跨云和统一开发体验。

## 4. 招聘方式与团队问题

- 4 份样本都属于 2026 周期并已关闭。通用 SWE 为 **General Hiring**，数据工程、性能测试和内部工程为 **Team-Specific**。
- 性能测试实习要与竞品数据库做对比分析，是少见的把基准测试作为主要工作的岗位。
- 内部工程实习做面向销售团队的内部应用和 AI 工具，与数据库内核没有直接关系。

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：复制与一致性、存储引擎、可信的性能测试方法。
- **更容易被自动化**：驱动示例代码、普通查询、内部表单应用。

## 6. 未核实

2027 与 2028 周期的实习岗位；向量检索收入；收购 Firebolt 后的产品整合。

## 7. 岗位样本

<!-- jobs:MongoDB -->
实习样本 4 份（具体团队或产品 3，集中招聘后匹配团队 1）；New Grad 0 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-MONGO-001 | [2026 - Software Engineering Intern, AMER](https://builtin.com/job/2026-software-engineering-intern-amer/7118855) | MongoDB 工程团队 | 数据库产品与服务的生产代码 | BS/MS | 2026 | Closed |
| JOB-MONGO-002 | [2026 - Data Engineering Intern, NYC](https://builtin.com/job/2026-data-engineering-intern-nyc/7461286) | MongoDB 数据管道与平台 | 内部数据管道与平台 | BS/MS | 2026 | Closed |
| JOB-MONGO-003 | [2026 - Performance Testing Engineering Intern, ATX](https://builtin.com/job/2026-performance-testing-engineering-intern-austin/7681636) | MongoDB 性能测试 | 与竞品数据库的性能测试与分析 | BS/MS | 2026 | Closed |
| JOB-MONGO-004 | [2026 - Software Engineering Intern - Internal Engineering, NYC](https://builtin.com/job/2026-software-engineering-intern-internal-engineering-nyc/7627751) | MongoDB 内部工程 | 面向 GTM 的内部应用与 AI 工具 | BS/MS | 2026 | Closed |
<!-- /jobs -->
