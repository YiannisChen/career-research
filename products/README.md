# 产品知识库

按产品深入。每个产品一个目录，结构固定，方便阅读和以后让网站直接读取。公司层面的研究在 [research/](../research/README.md)，这里不重复。

| 产品 | ID | 目标深度 | 状态 |
|---|---|---|---|
| [MLflow（Databricks）](databricks-mlflow/README.md) | PRD-003 | L3 | 样板，待验收 |

其余产品在样板验收后添加。

## 学习深度

| 级别 | 含义 |
|---|---|
| L1 Awareness | 知道产品做什么 |
| L2 Understanding | 理解业务、架构、使用场景 |
| L3 Hands-on | 用过产品或 API，完成实操 Lab |
| L4 Engineering | 读源码、复现核心模块或向上游贡献 |

## 目录与 metadata 约定

```text
products/<slug>/
  README.md       产品页：front matter + 固定章节
  resources.yaml  学习资源的唯一来源
  lab.md          实操：front matter + 步骤
  lab/            Lab 代码
```

新产品从 [_template/](_template/README.md) 复制。字段：

| 文件 | 必填字段 |
|---|---|
| 产品页 | `type` `id` `slug` `name` `company_id` `company` `category` `editions` `summary` `capabilities` `related_jobs` `target_level` `labs` `resources` `checked` |
| Lab | `type` `id` `product_id` `title` `level` `hours` `cost` `account_required` `verified_on` `steps` |
| 资源 | `order` `type` `edition` `title` `url` `teaches` `why` `access` `checked` |

- `id` 沿用 Dashboard 的 `PRD-` 编号，不改不复用；Lab 为 `LAB-<产品 ID>-NN`。
- `related_jobs` 只填 `data/jobs-*.csv` 里存在的 `job_id`；表外岗位写在正文并给链接。
- `capabilities` 从这里取值：`tracing` `evaluation` `observability` `reliability` `data-modeling` `distributed-systems` `authorization` `performance` `agent-runtime` `retrieval`。
- `steps` 是稳定的步骤 ID，以后记录学习进度时引用。
- 资源表由 `python3 tools/check_products.py --write` 生成，不要手改表格。
