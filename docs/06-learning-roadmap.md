# 学习路线：现在到 2027 年 6 月底

开头四周有一条可选的参考路径，在网站 Learning 的“工程实践”里（数据在 [plan.yaml](../knowledge/plan.yaml) 和 [tasks.yaml](../knowledge/tasks.yaml)），不设进周门槛；下面是更长周期的月度安排。

**目标：2027-06-30 可以投递 2028 暑期实习。** 能力和优先级见[能力地图](03-skills-capabilities.md)，项目里程碑见[项目路线](04-project-roadmap.md)，投递节奏见[招聘策略](05-recruiting-strategy.md)。

## 时间怎么分

我暂按每周 40 小时估算，具体安排随当周情况调整；记录两周实际时间后再修正。

| 事项 | 占比 | 每周约 |
|---|---|---|
| 独立编码与 mock（含英文） | 50% | 20 小时 |
| 主项目（含产品学习，产品每周不超过 8 小时） | 30% | 12 小时 |
| Catalyst 与开源 | 10% | 4 小时 |
| 申请材料 | 10% | 4 小时 |

时间不够时先停选修产品，再按[项目路线](04-project-roadmap.md)的删减顺序缩小主项目。不删独立编码和 M3。

## 月度计划

<!-- knowledge:months -->
| 时间 | 编码与英文 | 后端与分布式 | Agent、评测、权限 | 项目 | 开源 | 月底过关 |
|---|---|---|---|---|---|---|
| 12 月下旬（准备） | 装好本地环境，决定记录方式（计时、是否一次通过） | 读 Career Thesis 和能力地图 | 打开 MLflow Live Demo | — | — | 记录表建好 |
| 1 月：基线 | 无 AI 基线测试；数组、哈希、双指针、栈；第 1 次英文 mock | asyncio、pytest；事务隔离入门 | MLflow Lab（L3）；复盘 Catalyst 的 run 与事件重放 | M0 | 读 MLflow 贡献指南，本地跑通测试 | 基线记录写明题数、通过数、用时；不看资料白板讲清一次 Catalyst run |
| 2 月：单 worker | 链表、树、堆；写类题 rolling counter；1 次 mock | 幂等 API、超时与重试；第一个 CI | AgentCore（L2）与概念 Lab：状态丢失和重试 | M1 | 挑 3 个可复现的 tracing 或 evaluation issue | 设计文档写明为什么不用 Temporal；朴素重试的重复执行次数有记录 |
| 3 月：多 worker | 图、BFS/DFS；LRU、KV store；1 次 mock | lease 与 fencing；分布式基础选读；写冲突与热点 | Aurora DSQL（L2）读冲突规则，选做 Lab 的 conflict 和 retry | M2 | 复现 1 个 issue | 不看资料解释 lease 和 fencing 各防什么；学校书面答复 May 2029 能否毕业 |
| 4 月：故障报告 | 动态规划、区间；1 次 mock | 四个黄金指标、OpenTelemetry | 故障注入：可靠性证据 | M3 | 在 issue 里给出复现步骤和定位结论（MLflow 的 bug 由维护团队修） | 故障报告含分母与环境；检查 Medium 通过率；不稳定就把项目减半 |
| 5 月：权限与评测 | 混合限时练习；2 次英文 mock | 行级安全、审批与审计 | ServiceNow 概念 Lab（L2）；越权与评测进 CI；Catalyst 只修正确拒答 | M4 | 认领到 ready 且 enhancement 的 MLflow feature issue 再提 PR，否则换一个接受 bug 修复的项目（能否合并不由自己决定） | 故意配错权限时测试会失败；期望值独立于被测系统 |
| 6 月：可投递 | 过关测试：20 道陌生 Medium；补到累计 6 次以上英文 mock | 一次压测与优化；系统设计框架 | 10 分钟英文讲解主项目；按投递方向最多选 1 个选修产品 | M5 | 跟进 PR 评审 | 20 道中至少 14 道在 30 分钟内完成；一页简历每个数字有来源；演示和英文讲解可现场进行 |
<!-- /knowledge -->

## 每月看什么

<!-- knowledge:reading -->
| 时间 | 资源与 Lab（按顺序） |
|---|---|
| 12 月下旬（准备） | [官方 Live Demo](https://demo.mlflow.org/#/experiments/1) |
| 1 月：基线 | [Tech Interview Handbook：编码面试准备](https://www.techinterviewhandbook.org/coding-interview-prep/)、[NeetCode roadmap](https://neetcode.io/roadmap)、[Python asyncio 文档](https://docs.python.org/3/library/asyncio.html)、[pytest 入门](https://docs.pytest.org/en/stable/getting-started.html)、[PostgreSQL 事务隔离](https://www.postgresql.org/docs/current/transaction-iso.html)、[MLflow Lab](../products/databricks-mlflow/lab.md) |
| 2 月：单 worker | [Amazon Bedrock AgentCore Lab](../products/aws-bedrock-agentcore/lab.md)、[AWS Builders' Library：让重试安全的幂等 API](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)、[AWS Builders' Library：超时、重试与 jitter](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter)、[Temporal：Activity 与幂等](https://docs.temporal.io/activity-definition)、[Anthropic：Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)、[GitHub Actions 快速开始](https://docs.github.com/en/actions/writing-workflows/quickstart) |
| 3 月：多 worker | [Martin Kleppmann：分布式锁与 fencing token](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html)、[Operating Systems: Three Easy Pieces](https://pages.cs.wisc.edu/~remzi/OSTEP/)、[MIT 6.5840 Distributed Systems](https://pdos.csail.mit.edu/6.824/)、[Amazon Aurora DSQL Lab](../products/amazon-aurora-dsql/lab.md) |
| 4 月：故障报告 | [Google SRE Book：监控分布式系统](https://sre.google/sre-book/monitoring-distributed-systems/)、[OpenTelemetry Python 入门](https://opentelemetry.io/docs/languages/python/getting-started/) |
| 5 月：权限与评测 | [ServiceNow AI Platform Lab](../products/servicenow-ai-platform/lab.md)、[PostgreSQL 行级安全](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)、[OWASP LLM Top 10](https://genai.owasp.org/llm-top-10/) |
| 6 月：可投递 | [System Design in a Hurry（Hello Interview）](https://www.hellointerview.com/learn/system-design/in-a-hurry/introduction) |
<!-- /knowledge -->

产品页里的资源按需取用，不用全部看完。

## 产品学到什么程度

必修 4 个，其余按投递方向最多选 1 个。“已验证系统”只有 linux 的 Lab 还没有在 macOS 上跑过，Mac 上遇到问题时用 Linux 虚拟机或容器。

<!-- knowledge:tiers -->
| 产品 | 取舍 | 目标深度 | 安排 | 理由 | Lab 类型 | Lab 已验证系统 |
|---|---|---|---|---|---|---|
| [MLflow](../products/databricks-mlflow/README.md) | **必修** | L3 | 2027-01 | 免费、能真实使用产品，直接进主项目 M4 | 真实产品 | linux |
| [Amazon Bedrock AgentCore](../products/aws-bedrock-agentcore/README.md) | **必修** | L3 | 2027-02 | 恢复与幂等的边界，对应 M1–M2 | 概念实验 | linux |
| [Amazon Aurora DSQL](../products/amazon-aurora-dsql/README.md) | **必修** | L2 | 2027-03 | T2 团队方向；并发冲突和重试，对应 M2 | 概念实验 | linux |
| [ServiceNow AI Platform](../products/servicenow-ai-platform/README.md) | **必修** | L2 | 2027-05 | 最匹配岗位 T3；权限与审批，对应 M4 | 概念实验 | linux |
| [Lakebase](../products/databricks-lakebase/README.md) | 选修 | L2 | 按需 | 投 Databricks 或想深入数据系统时 | 概念实验 | linux |
| [Moveworks](../products/servicenow-moveworks/README.md) | 选修 | L2 | 按需 | 面试 ServiceNow Agent 方向时 | 概念实验 | linux |
| [Notion AI](../products/notion-ai/README.md) | 选修 | L2 | 按需 | 投 Notion、Glean 一类产品时 | 概念实验 | linux |
| [Snowflake Cortex](../products/snowflake-cortex/README.md) | 选修 | L2 | 按需 | 投 Snowflake 或数据产品时 | 概念实验 | linux |
| [Microsoft Foundry](../products/microsoft-foundry/README.md) | 选修 | L1 | 按需 | 投 Microsoft CoreAI 时升为 L2 | 概念实验 | linux |
<!-- /knowledge -->

## 怎样算真的掌握

<!-- knowledge:verification -->
| 级别 | 怎样算过 |
|---|---|
| L1 | 合上资料，用 2 分钟讲清产品解决什么问题 |
| L2 | 合上资料回答产品页“应能回答”的问题，画出架构并指出一个取舍 |
| L3 | 自己重做 Lab 关键步骤，改一处条件，运行前先写下预期结果；真实产品 L3 另需亲手用过产品本身 |
| L4 | 不看现成实现手写一个核心模块，或向上游提交 PR 并能解释评审意见 |
<!-- /knowledge -->

三条规则：

1. **只有自己独立做到才算。** Agent 跑通过的 Lab 只说明 Lab 能运行。仓库里的 `verified_on`、`亲手操作` 都是 agent 的验证记录，不是本人的学习记录。
2. **概念实验不等于用过产品。** 标“概念实验”的 Lab 只证明理解了工程问题，简历上不能写成使用过该产品。
3. **进度记在 [progress.yaml](../knowledge/progress.yaml)**，通过项必须附证据。目前为空。

## 每两周复盘

记录实际时间、Medium 通过情况、里程碑状态。连续两次落后就按上面的顺序删减，改 [roadmap.yaml](../knowledge/roadmap.yaml) 后重新生成本页。
