# Palantir

调研日期 2026-12-22 ｜ CO-024 ｜ PLTR

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026 Q3 营收 $2.313B，同比 95.9%；美国商业 $984M，+148%；美国政府 $953M，+96%。[事实，[SEC](../sources/sec-financials.md)；分部为公司口径]
- **怎么赚钱**：大额平台合同，按使用范围扩张。
- **谁用，谁付费**：一线运营、分析人员和军方使用，高层决策者付费。买的是把分散数据变成可以执行的业务操作。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| Foundry 与 Ontology | 数据表不能直接表达业务对象和可执行动作 | 对象模型、权限、写回源系统 |
| AIP 与 Sovereign AI | 模型接入敏感流程时缺少边界 | agent 的上下文、工具接口、身份与评测 [JD：Sovereign AI Systems] |
| Apollo、Rubix | 需要在隔离网络和多种云中部署 | 高安全 Kubernetes、分阶段发布、断网更新 [JD：Production Infrastructure] |
| 查询引擎 | 客户数据规模与查询类型差异大 | 计划优化、算子执行，基于 Spark 与 DataFusion [JD：Query Engines] |
| 数据连接器 | 客户系统陈旧且接口各异 | 变更捕获、回写、连接安全 [JD：Data Connectors] |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：高安全部署能力、政府资质、嵌入业务流程后的迁移成本。Ontology 的概念本身可以模仿，落地经验较难复制。
- **竞争与合作**：Databricks、Microsoft Fabric、Snowflake、企业自建。Palantir 与 Databricks 有联合架构。[[Databricks](https://www.databricks.com/dataaisummit/session/bridging-ontologies-lakehouses-palantir-aip-databricks-secure)]
- **规模差异 [推断]**：创业公司缺少涉密资质和大型实施能力，但可以在单一行业做得更轻。

## 4. 招聘方式与团队问题

- 11 份样本，9 份是 **Team-Specific**，工程问题写得很清楚，是理解平台架构的好材料。
- 通用 SWE 实习覆盖 Gotham、Foundry 和 Apollo。
- Year at Palantir 可选 FDSE 或 SWE。FDSE 不在本研究范围，统计时只看 SWE 部分。
- 7 份 JD 把持有或有资格申请美国安全许可列为条件之一，其中 Year at Palantir 只对政府方向写为必需；连接器、连接平台、隐私和查询引擎四份没有这项要求。[事实，JD]

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：查询引擎、隔离环境部署、细粒度权限、agent 操作边界。
- **更容易被自动化**：普通数据清洗、简单连接器、仪表板搭建。

## 6. 未核实

各团队实习人数；Ontology 与竞品的客观性能对比。

## 7. 岗位样本

<!-- jobs:Palantir -->
实习样本 11 份（具体团队或产品 9，集中招聘后匹配团队 2）；New Grad 21 份；有经验岗位对照样本 12 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-PALAN-001 | [Information Security Engineer, Internship](https://jobs.lever.co/palantir/ef725594-42dd-4f0d-ba8e-df8179dbc6cb) | Palantir 信息安全 | 安全改进项目，端到端负责 | Unknown | Unknown | Open |
| JOB-PALAN-002 | [Software Engineer, Internship](https://jobs.lever.co/palantir/373eb939-6f57-4836-8479-be79a5e07249) | Gotham、Foundry、Apollo 产品开发 | 数据平台功能开发 | Unknown | Unknown | Open |
| JOB-PALAN-003 | [Software Engineer, Internship - Connectivity Platform and Product](https://jobs.lever.co/palantir/130ee501-bd22-4d44-b651-39581ef97743) | Foundry Connectivity | 外部系统连接的 SDK、集成与 Agent 安全连接 | Unknown | Unknown | Open |
| JOB-PALAN-004 | [Software Engineer, Internship - Data Connectors](https://jobs.lever.co/palantir/45e4617d-d658-4b30-8dc9-378ca84a027a) | Foundry 数据连接器 | 导入导出、变更捕获、回写与连接器构建发布 | Unknown | Unknown | Open |
| JOB-PALAN-005 | [Software Engineer, Internship - Defense Tech](https://jobs.lever.co/palantir/8bcf4f33-0a79-4248-bbfd-49ac4be9dd8e) | Gotham 国防 | 态势图、告警分诊与资源规划工具 | Unknown | Unknown | Open |
| JOB-PALAN-006 | [Software Engineer, Internship - Infrastructure](https://jobs.lever.co/palantir/b229baac-494b-4a0d-9a13-2e38806e06f3) | Foundations 基础设施 | 三大平台共用的后端、构建与效率基础设施 | Unknown | Unknown | Open |
| JOB-PALAN-007 | [Software Engineer, Internship - Privacy & Civil Liberties Engineering](https://jobs.lever.co/palantir/09846827-b931-4a9f-bd64-c3bb8860187b) | 隐私与公民自由工程 | 访问控制、审计与数据保护相关产品 | Unknown | Unknown | Open |
| JOB-PALAN-008 | [Software Engineer, Internship - Production Infrastructure](https://jobs.lever.co/palantir/373367a9-3160-49d8-b7af-2efec062fad1) | Rubix、Apollo、Mission Manager | 高敏环境的 Kubernetes 平台与部署交付 | Unknown | Unknown | Open |
| JOB-PALAN-009 | [Software Engineer, Internship - Query Engines](https://jobs.lever.co/palantir/da774f81-c98c-4dcf-9b9c-949fd7d90a13) | Foundry 查询引擎 | 查询计划优化、算子执行与读写效率，基于 Spark 与 DataFusion | Unknown | Unknown | Open |
| JOB-PALAN-010 | [Software Engineer, Internship - Sovereign AI Systems](https://jobs.lever.co/palantir/cd64bcd4-50bb-4aeb-a135-4e0487ffd312) | Sovereign AI | Agent 的上下文、工具接口、身份权限与评测 | BS/MS | Unknown | Open |
| JOB-PALAN-011 | [Year at Palantir - Software Engineer, Internship](https://jobs.lever.co/palantir/655f9937-a4ce-4e7d-80e2-a6659af07329) | Year at Palantir（可选 FDSE 或 SWE） | 客户部署或平台开发；FDSE 部分不在目标范围 | 在读，学位未限定 | Unknown | Open |
<!-- /jobs -->
