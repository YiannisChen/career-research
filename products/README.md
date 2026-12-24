# 产品知识库

按产品深入。每个产品一个目录，结构固定，方便阅读和以后让网站直接读取。公司层面的研究在 [research/](../research/README.md)，这里不重复。

| 产品 | ID | 目标深度 | 状态 |
|---|---|---|---|
| [MLflow（Databricks）](databricks-mlflow/README.md) | PRD-003 | L3 | 样板，已验收 |
| [Bedrock AgentCore（AWS）](aws-bedrock-agentcore/README.md) | PRD-174 | L3 | 已验收 |
| [Aurora DSQL（AWS）](amazon-aurora-dsql/README.md) | PRD-175 | L3 | 已验收 |
| [Lakebase（Databricks）](databricks-lakebase/README.md) | PRD-001 | L3 | 已验收 |
| [ServiceNow AI Platform](servicenow-ai-platform/README.md) | PRD-176 | L3 | 已验收 |
| [Moveworks（ServiceNow）](servicenow-moveworks/README.md) | PRD-005 | L2 | 已验收 |
| [Microsoft Foundry](microsoft-foundry/README.md) | PRD-019 | L3 | 已验收 |
| [Notion AI](notion-ai/README.md) | PRD-138 | L3 | 已验收 |
| [Snowflake Cortex](snowflake-cortex/README.md) | PRD-040 | L3 | 已验收 |

每个产品学到什么程度、哪些必修，见[学习路线](../docs/06-learning-roadmap.md#产品学到什么程度)。上表的“目标深度”是页面内容做到的深度，不是每个人都要学到的深度。

## 学习深度

| 级别 | 含义 |
|---|---|
| L1 Awareness | 知道产品做什么 |
| L2 Understanding | 理解业务、架构、使用场景 |
| L3 Hands-on | 用过产品或 API，完成实操 Lab |
| L4 Engineering | 读源码、复现核心模块或向上游贡献 |

## 快速体验原则

每个产品页在第 1 节之前放 `## 快速体验`，让人几分钟内看到产品，让 agent 能从 front matter 直接取到入口：

1. 官方产品页和官方 Live Demo 或 playground 链接；没有就写明没有。
2. 真实 UI 截图（自己运行得到，或注明官方来源），自己截的放在 `images/`，只用合成数据；官方截图只链接原图，不复制进仓库；拿不到就写明原因，不用示意图冒充。
3. 推荐的体验顺序和预计时间。
4. 没有亲自打开过的入口要直接说明。

front matter 的 `screenshots` 是列表，可以为空 `[]`。自己的截图写 `file` 加 `caption`；官方截图写 `url`、`source`（原页面）加 `caption`。

## 目录与 metadata 约定

```text
products/<slug>/
  README.md       产品页：front matter + 固定章节
  resources.yaml  学习资源的唯一来源
  lab.md          实操：front matter + 步骤
  lab/            Lab 代码
  images/         快速体验截图
```

新产品从 [_template/](_template/README.md) 复制。字段：

| 文件 | 必填字段 |
|---|---|
| 产品页 | `official_url` `demo_url`（没有写 `null`） `screenshots` `type` `id` `slug` `name` `company_id` `company` `category` `editions` `summary` `capabilities` `related_jobs` `target_level` `labs` `resources` `checked` |
| Lab | `type` `id` `product_id` `title` `level` `hours` `cost` `account_required` `verified_on` `steps` |
| 资源 | `order` `type` `edition` `title` `url` `teaches` `why` `access` `minutes` `verification` `checked` |

资源字段取值：

| 字段 | 取值 |
|---|---|
| `type` | `product` `demo` `docs` `architecture` `blog` `paper` `video` `lab` `source` `trial` |
| `edition` | `oss` `managed` `both` |
| `access` | `open` `free-account` `paid` |
| `minutes` | 预计学习分钟数（估计值），未知写 `null` |
| `id` | 稳定 ID：`demo` `trial` 用 `EXP-<产品 ID>-NN`，`lab` 用 Lab 的 `LAB-` ID，其余用 `RES-<产品 ID>-NN`；不改不复用 |
| `experience` | 只有 `demo` `trial` `lab` 需要，见下节 |
| `verification` | `hands-on` 亲手操作过；`read` 读过页面内容；`title-only` 只核对标题与发布者；`link-only` 只确认链接可达；`unverified` 没能打开 |

### 真实产品体验与概念实验

网站记录学习进度时，两类不能混在一起：

| `experience` | 含义 | 能说明什么 |
|---|---|---|
| `product` | 操作了产品本身（含开源版、官方 playground、自己账号里的服务） | 用过这个产品 |
| `walkthrough` | 点击式导览，不操作真实环境 | 看过界面 |
| `concept` | 本地用别的系统或组件复现工程问题 | 理解概念，**不算用过产品** |

`demo` `trial` 资源带 `id`（`EXP-<产品 ID>-NN`），`lab` 资源的 `id` 和 `experience` 与 Lab front matter 一致。Lab 另写 `runs`（实际运行的是什么）、`platforms`（预期可用）和 `verified_platforms`（实际跑过）。

- `id` 沿用 Dashboard 的 `PRD-` 编号，不改不复用；Lab 为 `LAB-<产品 ID>-NN`。
- `related_jobs` 只填 `data/jobs-*.csv` 里存在的 `job_id`；表外岗位写在正文并给链接。
- `capabilities` 从这里取值：`tracing` `evaluation` `observability` `reliability` `data-modeling` `distributed-systems` `authorization` `performance` `agent-runtime` `retrieval`。
- `steps` 是稳定的步骤 ID，以后记录学习进度时引用。
- 资源表由 `python3 tools/check_products.py --write` 生成，不要手改表格。
