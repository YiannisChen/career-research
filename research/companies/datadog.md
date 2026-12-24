# Datadog

调研日期 2026-12-22 ｜ CO-021 ｜ DDOG

> 标签：[事实] 有来源，[第三方] 媒体或分析机构，[推断] 我的判断。没有链接的产品与客户描述来自岗位原文或公开产品常识，本轮未逐条核对。本页不含个人匹配度、优先级或投递建议。

## 1. 商业模式与客户

- 2026 Q3 营收 $1.197B，同比 35.2%。[事实，[SEC](../sources/sec-financials.md)]
- **怎么赚钱**：按主机、日志量、追踪量和功能模块收费。
- **谁用，谁付费**：SRE 与开发者使用，工程部门付费。买的是更短的故障定位时间和统一的数据视图。
- 账单随数据量增长，所以客户会主动控制采集量，降低存储成本因而与产品竞争力直接相关。[推断]

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| Husky 事件存储 | 日志和事件量大且查询不可预测 | 数据写入对象存储，列式格式，计算与存储分离，精确一次写入与后台合并 [[Datadog](https://datadoghq.com/blog/engineering/introducing-husky)] |
| Husky 查询 | 在海量文件中快速找到少量结果 | 用分区统计信息跳过无关文件，多级缓存，租户隔离 [[Datadog](https://datadoghq.com/blog/engineering/husky-query-architecture)] |
| 合并与压缩 | 小文件拖慢查询 | 合并频率、写放大与查询成本之间取舍 [[Datadog](https://datadoghq.com/blog/engineering/husky-storage-compaction)] |
| Bits AI | 故障排查依赖少数专家 | 向 agent 提供拓扑、依赖和变更历史，限制可执行的修复，并用评测衡量 [JD：Infrastructure Experiences] |

## 3. 壁垒、竞争与公司规模

- **壁垒 [推断]**：大量集成、统一数据模型、客户已配置的看板与告警。
- **竞争**：Grafana、Splunk、Dynatrace、New Relic、云厂商自带监控、Snowflake 的 Observe。OpenTelemetry 降低了采集端的锁定。
- **规模差异 [推断]**：大平台数据齐全；创业公司可用更低存储成本或 AI 排障切入。

## 4. 招聘方式与团队问题

- 夏季 SWE 实习为 **General Hiring**，正文列出高吞吐指标与日志的采集、聚合和分析，也列出 Bits AI 和 App Builder。样本已关闭，来自存档。
- 研究实习面向 PhD。
- 有经验岗位给 agent 的定义很具体：agent 需要依赖图、影响范围和节省 token 的结构化回答。[事实，JD]

## 5. 能力的持久性 [推断]

- **更可能保持高门槛**：高吞吐写入、列式存储、多租户查询、故障因果判断。
- **更容易被自动化**：标准看板、常规告警规则、集成样板。

## 6. 未核实

Bits AI 自动处理的准确率；2027 夏季岗位的最新开放时间。

## 7. 岗位样本

<!-- jobs:Datadog -->
实习样本 2 份（具体团队或产品 1，集中招聘后匹配团队 1）；New Grad 0 份；有经验岗位对照样本 3 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-DATAD-001 | [Research Science Intern (PhD)](https://careers.datadoghq.com/detail/8288916/?gh_jid=8288916) | Datadog 研究 | 自选与可观测性相关的研究问题，PhD | PhD | Unknown | Open |
| JOB-DATAD-002 | [Software Engineering Intern (Summer)](https://builtin.com/job/software-engineering-intern-summer/7070252) | Datadog 工程团队 | 高吞吐指标、日志与应用数据的采集、聚合与分析；也列出 Bits AI、App Builder | 在读，学位未限定 | Unknown | Closed |
<!-- /jobs -->
