# Databricks 产品与架构：Lakebase、Genie、Agent 评测

> **Preliminary Findings**：本页来自第一批研究，样本只有 22 份 JD。其中的优先级、匹配度、个人建议和项目内容暂不作为决策依据。最新市场研究见 [Phase 1B 跨公司总结](../market-trends/phase-1b-cross-company-summary.md)。

调研日期 2026-12-22。性能数字均为厂商自报。

## Lakebase：把 Postgres 的计算与存储拆开

**解决的问题**：传统 Postgres 把 WAL 和数据文件放在同一台机器，扩容、建副本和做分析都会争抢同一份硬件。

**写入路径 [事实]**
1. Postgres compute 是无状态的，可以随时启停。
2. 提交时，WAL 复制到 3 个 Safekeeper 组成的 quorum，不依赖本地磁盘刷写。
3. Pageserver 异步消费 WAL，生成数据页并写入 object storage。
4. 读取先查 buffer pool，再查本地缓存，未命中才访问 Pageserver。

来源：[Reynold Xin 工程博客，2026-06-30](https://www.databricks.com/en/blog/lakebase-ltap-rethinking-database-storage)、[PVLDB 2026 论文](https://www.vldb.org/pvldb/vol19/p4385-pandis.pdf)

**取舍**

| 设计 | 得到 | 付出 |
|---|---|---|
| 计算存储分离 | 中位启动时间低于 500 ms，可缩到零 | 缓存未命中多一次网络往返 |
| Copy-on-write branch | 创建分支是 O(1) 元数据操作 | 分支层级深时读取变慢；不支持 merge |
| 保留历史做 PITR | 可恢复到任意时间点 | 生产环境空间放大约 7 倍 |
| 分析引擎直读存储 | TPC-H 总时间约快 10 倍 | 并发 OLTP 下扫描变慢 1.76 倍 |

**LTAP**：Pageserver 把行存页面转成 Parquet。分析查询先取得当前 LSN，读取已落盘数据，再合并尚未落盘的变更。这样只有一份数据，不需要 CDC 同步第二份。

**对你的意义**：“先确认系统真实状态到了哪个位点，再决定怎么恢复”与你核对区块高度、用 receipt 判断是否重试是同一类推理。这是很好的面试连接点，但需要补 WAL、MVCC、quorum 的基础。

## Genie：企业 agent 的难点是上下文

- Genie Ontology 于 2026-11-11 GA。它从 dashboard、SQL 和 notebook 提取业务定义，再用 OntoRank 按权威性、认证、使用热度和时效解决定义冲突。[事实，[官方博客](https://databricks.com/blog/announcing-ga-genie-ontology)]
- 官方测试中 Genie 通过率 91%，两个对照 agent 为 45% 和 58%。测试由 Databricks 与 Turing 设计，对照对象匿名，**不能当作独立结论**。
- 2026-12-16 宣布的 Unity Ontology 把这层 context 开源到 Unity Catalog OSS，并通过统一的 MCP 提供给其他 agent。[事实，新闻稿]

## coSTAR：Databricks 自己怎样测试 agent

[官方博客，2026-03-20](https://www.databricks.com/blog/costar-how-we-ship-ai-agents-databricks-fast-without-breaking-things)

- 流程是 Scenario、Trace、Assess、Refine。先保存完整 trace，再单独评分，所以改 judge 不必重跑 agent。
- judge 也要被测试：专家给几十个样本打分，再校准 LLM judge。
- 检查分三类：确定性规则、LLM judge、运行指标（token、tool failure、latency）。
- 作者承认的难题：不确定性、单次运行数十分钟、错误层层传导、测试集过窄导致过拟合。
- 结果：验证一次改动从约两周缩短到数小时。[公司自报]

Catalyst 已经有 trace 和对照评测，缺少的是 judge 校准、场景版本管理和 CI 回归。

## 长期价值判断 [推断]

| 能力 | 未来 2–3 年的门槛 | 理由 |
|---|---|---|
| WAL、MVCC、consistency | 高 | 概念稳定，AI 能写代码但难替人判断正确性 |
| Agent evaluation 与 fault attribution | 高 | 公司公开承认尚未解决 |
| 语义层与权限治理 | 中高 | 依赖真实企业数据，个人项目难复现 |
| Prompt 与框架 API | 低 | 更新快，替代成本低 |

内部团队边界和具体代码架构没有公开资料，均为 Unknown。
