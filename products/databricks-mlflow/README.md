---
type: product
id: PRD-003
slug: databricks-mlflow
name: MLflow
company_id: CO-006
company: Databricks
category: [agent-observability, ai-evaluation, mlops]
editions: [oss, databricks-managed]
summary: 记录 Agent 每一步做了什么，并用同一批记录做评测和回归
capabilities: [tracing, evaluation, observability, reliability, data-modeling]
related_jobs: [JOB-NOW-001, JOB-NOW-008, JOB-NOTIO-001, JOB-NG-088, JOB-DBX-001]
target_level: L3
labs: [lab.md]
resources: resources.yaml
verified_version: "3.19.0"
official_url: https://mlflow.org/
demo_url: https://demo.mlflow.org/#/experiments/1
screenshots:
  - file: images/trace-detail.png
    caption: 写入超时后盲目重试，trace 里出现两个 grant_role
  - file: images/evaluation-runs.png
    caption: 同一批 8 个案例上 v1 与 v2 的评测结果
checked: 2026-12-24
---

# MLflow

> Agent 出错时，最终回答可能看起来是对的。MLflow 让你看到中间每一步，把失败的案例攒成测试集，改完代码后用同一批案例证明没有变差。

标注：**事实**有来源；**实测**是我在本地 3.19.0 上跑出来的；**推断**是判断。动手部分见 [Lab](lab.md)，约 3 小时。

## 快速体验

**体验类型**：Live Demo 和 [Lab](lab.md) 都是真实产品（开源版）。

[官网](https://mlflow.org/) · [官方 Live Demo](https://demo.mlflow.org/#/experiments/1) · [本地 Lab](lab.md)

| 顺序 | 做什么 | 时间（估计） |
|---|---|---|
| 1 | 看下面两张图 | 2 分钟 |
| 2 | 打开 Live Demo，依次看 Traces、Evaluation runs、Prompts | 15 分钟 |
| 3 | 想在本地改数据：`uvx mlflow demo`，它会启动带示例数据的 server | 5 分钟 |
| 4 | 做 [Lab](lab.md) | 约 3 小时 |

官网首页链接了这个 Live Demo。2026-12-24 用无界面浏览器打开过它的 Traces、Evaluation runs、Prompts 三个列表页，均加载出示例数据；没有点进单条记录，也没有做任何操作。`mlflow demo` 在 3.19.0 上启动成功（实测）。

**Trace**：写入超时后重试，回答是 `granted`，实际写了两次。

![MLflow trace 详情：permission_agent 下有一个报错的 grant_role 和一个重试成功的 grant_role，输出 writes 为 2](images/trace-detail.png)

**Evaluation**：同一批案例，v1 是 0.75 和 0.625，v2 都是 1.0。

![MLflow Evaluation runs 页面：v1 与 v2 两次评测的指标对比](images/evaluation-runs.png)

截图来自本仓库 Lab 的本地运行（3.19.0，合成数据）。

## 1. 定位与核心功能

开源 AI 工程平台，Apache-2.0（[GitHub](https://github.com/mlflow/mlflow)，事实）。最早用于 ML 实验记录和模型注册，MLflow 3 起把 GenAI 和 Agent 放到中心。本页只看 GenAI 部分。

| 功能 | 一句话 |
|---|---|
| Tracing | 一次请求记为一棵 span 树：输入、输出、耗时、错误、token 与成本 |
| Evaluation | 对一批案例运行应用，用 scorer 打分，结果按版本比较 |
| Datasets 与反馈 | 把线上失败和人工标注攒成可复用的测试集 |
| 自动评测 | 对新 trace 抽样打分 |
| Prompt、版本、AI Gateway | 管理提示词和模型调用入口（本页不展开） |

## 2. 用户、问题与商业价值

| 谁 | 问题 | MLflow 给什么 |
|---|---|---|
| 应用工程师 | Agent 为什么这次调错了工具 | 逐步的 trace |
| 团队负责人 | 换模型或提示词后敢不敢上线 | 固定测试集上的对比和门槛 |
| 平台与合规 | 谁能看生产对话，数据放哪里 | 自托管，或托管版的 Unity Catalog 权限 |

**商业价值（推断）**：MLflow 本身免费。Databricks 靠它带动用量：trace 存进 Unity Catalog，评测和监控消耗 SQL warehouse、job 和模型调用。Databricks 招聘原文称开源包月下载超过 3,000 万（[JD](https://databricks.com/company/careers/open-positions/job?gh_jid=8926498002)，公司自报）。

## 3. 实际使用流程

```mermaid
flowchart LR
  I["1 接入<br/>autolog 或 @mlflow.trace"] --> T["2 看 trace<br/>找失败"] --> D["3 进测试集<br/>写期望结果"] --> E["4 评测<br/>code scorer 或 LLM judge"] --> G["5 设门槛<br/>CI 里拦截"] --> M["6 上线后抽样打分"] --> T
```

具体例子（[Lab](lab.md) 的场景，实测）：权限申请 Agent 在写入超时后直接重试，返回 `granted`，看起来正确，实际写了两次。只检查最终回答发现不了；读 trace 的 scorer 能发现。修复后，同一批 8 个案例的两项指标从 0.750、0.625 变为 1.000、1.000。

典型场景：客服与 RAG 回答质量、多步工具调用排障、发布前回归、传统 ML 的实验与模型版本。

## 4. 架构与组件

```mermaid
flowchart TD
  A["应用 + MLflow SDK<br/>（基于 OpenTelemetry）"] -->|"内存队列，后台线程导出"| S["Tracking Server<br/>FastAPI + UI"]
  O["任意 OTel SDK"] -->|"OTLP /v1/traces"| S
  S --> B["Backend Store<br/>SQLite / PostgreSQL / MySQL / MSSQL<br/>trace_info、spans、assessments"]
  S --> R["Artifact Store<br/>本地目录或对象存储"]
  S --> J["自动评测<br/>经 AI Gateway 调 LLM judge"]
```

- SDK 建在 OpenTelemetry SDK 上，所以 MLflow 的 span 和 FastAPI 等自动埋点能合成一棵树（[博客](https://mlflow.org/blog/opentelemetry-tracing-support/)，事实）。
- Backend Store 放元数据和 span，Artifact Store 放大文件（[架构](https://mlflow.org/docs/latest/self-hosting/architecture/overview/)，事实）。
- `spans` 表每行一个 span：时间、类型、状态是独立列，完整内容是一个 JSON 字段（实测）。

## 5. 工程难点与取舍

| 取舍 | 得到 | 付出 | 依据 |
|---|---|---|---|
| 异步导出 | 500 条 trace 的应用循环约 0.3 秒；同步写入约 21 秒 | 进程退出前要 flush；崩溃可能丢数据（推断） | 实测，本地单机 |
| 队列满时丢弃而不阻塞 | 观测系统不拖垮业务 | 队列设为 10、1 个 worker 时，500 条丢了 490 条，只有一条 warning | 实测；默认队列 1000、10 个线程，默认配置下未丢 |
| 后台导出有重试 | server 挂掉时业务调用仍是 0.2 秒返回 | 进程退出时 flush 等了约 4 分钟才放弃；启动阶段的 `set_experiment` 是同步调用，默认约 4 分钟后抛异常 | 实测，[Lab](lab.md) 第 4 步 |
| 按 trace 采样 | 存储和打分成本下降 | 罕见故障可能正好没被采到 | [文档](https://mlflow.org/docs/latest/genai/tracing/prod-tracing/) |
| span 内容整体存 JSON | schema 灵活，任意框架都能放 | 按内容检索和长期保留变难（推断） | 实测表结构 |
| 执行与打分分离 | 改 scorer 不用重跑 Agent | trace 必须记全打分所需的字段 | [coSTAR](https://www.databricks.com/blog/costar-how-we-ship-ai-agents-databricks-fast-without-breaking-things) |
| 指标只对“有分数的行”求均值 | 个别打分失败不会中断整次评测 | 4 个案例里 3 个没分数，mean 仍是 1.000；门槛只看 mean 会误放行 | 实测与源码 `genai/scorers/aggregation.py`，[gate.py](lab/gate.py) |
| LLM judge | 能评开放回答 | 要花钱、有波动，judge 本身需要用专家样本校准 | 同上 |

所以它**不能当审计日志**：采样和丢弃都是正常行为。需要“每一次写操作都有记录”时，要放在业务数据库的事务里（推断）。这正是[候选主项目](../../docs/04-project-roadmap.md)区分事件表和观测数据的原因。

## 6. 开源 MLflow 与 Databricks Managed MLflow

API 和数据模型相同，代码可迁移（[官方 FAQ](https://learn.microsoft.com/en-us/azure/databricks/mlflow3/genai/tracing/faq)，事实）。差别在谁运维、数据放哪里、线上评测做到什么程度。

| | 开源 | Databricks Managed |
|---|---|---|
| 运维 | 自己部署 server、数据库和对象存储 | 托管 |
| Trace 存储 | 关系数据库 | Unity Catalog 的 Delta 表（推荐），OTel 格式，可用 SQL 查（[文档](https://docs.databricks.com/aws/en/mlflow3/genai/tracing/trace-unity-catalog)） |
| 容量 | 取决于你的数据库 | 存在 experiment 里每个上限 10 万条；存 UC 不限 |
| 权限与审计 | server 自带认证与 RBAC 能力，企业级集成要自己做 | Workspace 与 Unity Catalog 权限、审计日志 |
| 线上打分 | 有自动评测，只支持 LLM judge，经 AI Gateway；code scorer 仅实验性支持（[文档](https://mlflow.org/docs/latest/genai/eval-monitor/automatic-evaluations/)） | 定时监控服务（Beta），支持 `@scorer`，每个 experiment 最多 20 个（[文档](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/production-monitoring)） |
| 费用 | 软件免费；机器和 judge 调用自付 | 按用量。监控即使没有新 trace 也会查询 SQL warehouse |

常见误区：“开源版没有线上评测和人工审阅”。3.19.0 的开源 UI 里有 Judges 和 Review 页面（实测，功能深度未逐一测试）；官方 FAQ 列为托管版独有的是托管的 Review App 和持续监控服务。

**试用**：[Free Edition](https://www.databricks.com/learn/free-edition) 免费、仅限非商业用途，有每日配额，超额后当天停算力（[限制](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)，事实）。监控等功能在 Free Edition 是否可用：Unknown。单价未核实。**本地 Lab 不需要任何账号。**

## 7. 竞争与替代

| 产品 | 授权与部署 | 相对 MLflow |
|---|---|---|
| [Langfuse](https://langfuse.com/compare/mlflow) | 核心 MIT，可自托管，span 存 ClickHouse | 更专注 LLM 应用；上述对比页是 Langfuse 自己写的 |
| [Arize Phoenix](https://arize.com/docs/phoenix/self-hosting/license) | Elastic License 2.0，可免费自托管 | 同样走 OpenTelemetry 路线 |
| [LangSmith](https://docs.langchain.com/langsmith/self-hosted) | 闭源服务，自托管需 Enterprise | 与 LangChain 生态结合紧 |
| OTel 加通用 APM | 自己组合 | 有链路追踪，缺测试集和评测 |

**MLflow 的优势（推断）**：已有 ML 团队在用；传统 ML 和 Agent 在一处；进了 Databricks 后 trace 和业务数据同一套权限与 SQL。技术本身的可替代性高，壁垒主要在分发和数据所在位置。

## 8. 团队与真实 JD

| 岗位 | 性质 | 原文要点 |
|---|---|---|
| [Staff SWE, Databricks AI（Bengaluru）](https://databricks.com/company/careers/open-positions/job?gh_jid=8926498002) | MLflow 团队本身。**不在美国、10 年以上经验，只作能力参照** | 大规模写入与查询 traces、metrics、artifacts；生产环境评测 Agent；Scala 或 Java |
| [Sr. Staff SWE, Agentic Applications](https://databricks.com/company/careers/open-positions/job?gh_jid=8635182002) | MLflow 的内部用户。资深岗 | 用评测和 tracing 对 Agent 质量负责 |
| `JOB-DBX-001` Databricks SWE Intern | 实际可投的实习 | 全工程池，未提 MLflow |

2026-12-24 查看 Databricks 招聘板（721 条），没有发现点名 MLflow 的美国实习或 New Grad 岗位。**所以学 MLflow 是练能力，不是瞄准某个团队。**

## 9. 可迁移能力、与目标岗位和 Catalyst 的关系

| 能力 | 在 MLflow 里练什么 | 对应岗位（[目标岗位](../../docs/02-target-roles.md)） |
|---|---|---|
| Tracing 与排障 | span 树、OTel、定位失败步骤 | `JOB-NOW-008`（JD 写明 OpenTelemetry）、`JOB-NOW-001`（生产监控） |
| 评测与回归 | 数据集、scorer、发布门槛 | `JOB-NOTIO-001`（JD 写明搭建评测集） |
| 写入密集的后端 | 异步导出、背压、表结构 | `JOB-NG-088`（能力标尺） |

**与 Catalyst**：仓库记录 Catalyst 已有 trace 和对照评测，缺 judge 校准、场景版本管理和 CI 回归（[记录](../../research/products/databricks-lakebase-genie.md)）。可做的小实验（建议，未在 Catalyst 代码上验证）：

1. 不改现有存储，用 OTLP 或一个适配脚本把几十次历史运行导成 trace。
2. 把“应拒答”和“应回答”的案例做成 dataset，分别算错误拒绝和错误回答。
3. 加一个门槛脚本进 CI。

能回答的面试问题是“你怎么知道改动没有让系统变差”。

## 10. 项目与学习机会

| 想法 | 工程深度 | 建议 |
|---|---|---|
| 给 Catalyst 加评测门槛（上面三步） | 中 | 优先，成本低 |
| 复现并修一个 tracing 或 evaluation 的上游 issue | 高 | L4 目标；先读贡献指南 |
| 量化队列、采样、批量参数对丢失率和延迟的影响 | 中 | Lab 第 5 步扩展成报告 |

**L4 源码入口**（3.19.0，路径实测存在）：`mlflow/tracing/provider.py`（采样器）、`mlflow/tracing/export/async_export_queue.py`（队列与丢弃）、`mlflow/server/otel_api.py`（OTLP 接收）、`mlflow/store/tracking/sqlalchemy_store.py` 的 `start_trace` 与 `log_spans`、`mlflow/genai/evaluation/harness.py`（评测执行）。

## 学习深度

| 级别 | 做到什么 | 过关问题 |
|---|---|---|
| L1 | 读本页第 1、2 节 | MLflow 解决什么问题 |
| L2 | 读第 3–7 节和资源 3、5、6 | 开源与托管差在哪；为什么它不是审计日志 |
| L3 | 完成 [Lab](lab.md) | 为什么要读 trace 打分；丢 trace 怎么发现 |
| L4 | 读源码，复现一个 issue 或提 PR | 导出路径在哪里可能丢数据 |

## 学习资源（按推荐顺序）

<!-- resources:begin -->
| # | 资源 | 类型 | 版本 | 体验 | 学什么 | 为什么看 | 分钟（估） | 验证 | 访问 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | [MLflow 官网](https://mlflow.org/) | product | oss | — | 产品包含哪些能力 | 五分钟建立整体印象 | 5 | 读过 | 公开 |
| 2 | [官方 Live Demo](https://demo.mlflow.org/#/experiments/1) | demo | oss | 真实产品 | 带示例数据的 trace、评测、issue 和 prompt 界面 | 不安装就能看到产品长什么样 | 15 | 读过 | 公开 |
| 3 | [LLM 与 Agent Tracing 总览](https://mlflow.org/docs/latest/genai/tracing/) | docs | oss | — | trace 和 span 记录什么，有哪些接入方式 | 后面所有功能都建立在 trace 上 | 20 | 读过 | 公开 |
| 4 | [本仓库 Lab：权限申请 Agent](lab.md) | lab | oss | 真实产品 | 追踪、评测、发布门槛、存储结构、过载丢数据 | 读完总览就动手，再回头读架构会快很多 | 180 | 亲手操作 | 公开 |
| 5 | [自托管架构总览](https://mlflow.org/docs/latest/self-hosting/architecture/overview/) | architecture | oss | — | SDK、Tracking Server、Backend Store、Artifact Store 的分工 | 对照 Lab 里生成的 SQLite 表看 | 20 | 读过 | 公开 |
| 6 | [生产环境 Tracing](https://mlflow.org/docs/latest/genai/tracing/prod-tracing/) | docs | oss | — | 异步导出、队列、采样和轻量 SDK | 解释 Lab 第 5 步看到的现象 | 20 | 读过 | 公开 |
| 7 | [MLflow 的 OpenTelemetry 支持](https://mlflow.org/blog/opentelemetry-tracing-support/) | blog | oss | — | 用 OTLP 接入不依赖 MLflow SDK 的应用 | 理解开放协议换来什么 | 10 | 读过 | 公开 |
| 8 | [自定义 code-based scorer](https://mlflow.org/docs/latest/genai/eval-monitor/scorers/custom/) | docs | oss | — | scorer 能拿到哪些输入，返回什么 | 把业务规则写成可回归的检查 | 20 | 读过 | 公开 |
| 9 | [Evaluation Dataset](https://mlflow.org/docs/latest/genai/datasets/) | docs | oss | — | 从线上 trace 积累测试集；需要 SQL backend | 评测质量主要取决于测试集 | 15 | 读过 | 公开 |
| 10 | [自动评测（线上打分）](https://mlflow.org/docs/latest/genai/eval-monitor/automatic-evaluations/) | docs | oss | — | LLM judge 如何对新 trace 抽样打分，哪些限制 | 开源版与托管版差异最容易说错的地方 | 15 | 读过 | 公开 |
| 11 | [coSTAR：Databricks 怎样测试自己的 Agent](https://www.databricks.com/blog/costar-how-we-ship-ai-agents-databricks-fast-without-breaking-things) | blog | managed | — | 执行与打分分离、judge 也要校准、检查分层 | 本清单里最值得精读的工程文章；结果数字是公司自报 | 30 | 读过 | 公开 |
| 12 | [How to Evaluate Healthcare AI Agents（Databricks Events）](https://www.youtube.com/watch?v=SmyNznsqClw) | video | managed | — | LLM judge 加人工反馈的评测流程 | 官方活动频道的行业案例。只核对了标题和发布者，内容未看 | 未知 | 只看标题 | 公开 |
| 13 | [MLflow 3.0, The Future of AI Agents（AAIF Live）](https://www.youtube.com/watch?v=ROlUmzOIQ6A) | video | oss | — | MLflow 3 面向 Agent 的定位 | 只核对了标题和发布者，内容未看 | 未知 | 只看标题 | 公开 |
| 14 | [MLflow for LLM Evaluation, Tracing（Ram Vegiraju）](https://www.youtube.com/watch?v=t40lojHOry8) | video | both | — | 第三方动手教程 | 想看操作演示时用。只核对了标题和发布者，内容未看 | 未知 | 只看标题 | 公开 |
| 15 | [mlflow/mlflow（Apache-2.0）](https://github.com/mlflow/mlflow) | source | oss | — | 源码、issue 和贡献指南 | L4 阅读与提 PR | 60 | 读过 | 公开 |
| 16 | [Databricks 上的 MLflow 3 GenAI 入门路径](https://docs.databricks.com/aws/en/mlflow3/genai/getting-started) | docs | managed | — | 接入、排查、反馈、评测、监控五个阶段 | 和开源流程对照，看平台多做了什么 | 30 | 读过 | 公开 |
| 17 | [Trace 存入 Unity Catalog](https://docs.databricks.com/aws/en/mlflow3/genai/tracing/trace-unity-catalog) | docs | managed | — | OTel 格式的 Delta 表、权限和容量 | 托管版最主要的架构差异 | 15 | 读过 | 公开 |
| 18 | [生产监控（Beta）](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/production-monitoring) | docs | managed | — | 定时抽样打分、上限和费用来源 | 了解线上评测的成本结构 | 20 | 读过 | 公开 |
| 19 | [Databricks Free Edition](https://www.databricks.com/learn/free-edition) | trial | managed | 真实产品 | 免费体验托管版（可选） | 做完本地 Lab 后想看平台差异时再注册 | 30 | 读过 | 免费账号 |
<!-- resources:end -->
