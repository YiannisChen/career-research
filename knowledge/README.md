# 知识数据层

岗位、公司、产品、能力、资源和项目之间的关系记录在这里，供人、agent 和以后的网站读取。正文仍在 `docs/` 和 `products/`。

| 文件 | 内容 | ID |
|---|---|---|
| [companies.yaml](companies.yaml) | 有研究报告的公司 | `CO-`（沿用 Dashboard） |
| [roles.yaml](roles.yaml) | 代表岗位、要求矩阵 | `T1`–`T6` 与 `job_id` |
| [problems.yaml](problems.yaml) | 业务问题 → 工程问题 → 壁垒 | `PROB-` |
| [capabilities.yaml](capabilities.yaml) | 可迁移能力、CS 基础、工程判断 | `CAP-` |
| [skills.yaml](skills.yaml) | 工具与框架技能 | `SKL-` |
| [resources.yaml](resources.yaml) | 跨产品的学习资源 | `RES-GEN-` |
| [projects.yaml](projects.yaml) | 项目与里程碑 | `PRJ-`、`M0`–`M5` |
| [roadmap.yaml](roadmap.yaml) | 到 2027-06 的月度计划、产品取舍、过关方式 | 月份 |
| [segments.yaml](segments.yaml) | 业务单元、产品类别与产品位置（目前只有 Amazon） | `SEG-` |
| [teams.yaml](teams.yaml) | 岗位所属团队与依据 | `job_id` |
| [company-resources.yaml](company-resources.yaml) | 公司级学习资源 | `RES-CO-` |
| [comparisons.yaml](comparisons.yaml) | 产品横向比较表 | `CMP-` |
| [progress.yaml](progress.yaml) | 本人的学习进度，agent 不得代填 | 引用上述 ID |
| [library.yaml](library.yaml) | 网站 Learning 的资料库和招聘快捷入口 | 自定 id |
| [learning-plan.yaml](learning-plan.yaml) | 当前学习重点（与资料、进度分开） | 引用 library 的 id |
| [strategy.yaml](strategy.yaml) | 网站 Strategy 页的简版 | — |
| [financials.yaml](financials.yaml) | 公司财务图数据 | `CO-` |
| [index.json](index.json) | 生成物：全部实体与反向链接，网站读这一个文件 | — |

产品与其资源、Lab 的 metadata 在 [products/](../products/README.md)，岗位原始字段在 [data/](../data/README.md)，这里只引用 ID。

改动后运行（需要 PyYAML）：

```bash
python3 tools/build_knowledge.py --write   # 校验引用，重新生成 docs 中的表格和 index.json
python3 tools/build_knowledge.py           # 只检查
```

ID 一旦分配就不改、不复用。新增实体时，反向链接不用手写。
