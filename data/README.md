# 数据说明

| 文件 | 内容 |
|---|---|
| [jobs-intern.csv](jobs-intern.csv) | 去重后的美国相关 Intern JD，本次分析的主样本 |
| [jobs-new-grad.csv](jobs-new-grad.csv) | New Grad 与 Early Career，单独统计 |
| [jobs-experienced-sample.csv](jobs-experienced-sample.csv) | 有经验工程岗位的对照抽样，每家公司最多 12 条，不代表总量 |
| [stats.json](stats.json) | 报告引用的全部分布 |

## 字段

- `status`：Open 表示 2026-12-22 官方招聘板或发现渠道仍显示在招；Closed 表示已下架，只看到归档页或第三方镜像。
- `cycle`：JD 或标题写明的招聘周期。`2027` 表示只写了年份，未写季节。
- `hiring`：集中招聘后匹配团队、具体团队或产品、按技术方向招聘。根据 JD 正文人工判断。
- `team`、`theme`、`duty`：阅读 JD 后人工概括，不是原文。
- `audience`：JD 写明的在读学位。`在读，学位未限定` 表示只要求在读。
- `skills_req`、`skills_pref`：在必需与加分段落中按词表识别的技能。JD 没有清楚分段时为 Unknown。
- `skills`：在 JD 全文中识别的技能，可能包含公司介绍里的词，因此偏高。
- `sponsorship`：只反映 JD 原文。Unknown 表示没有提到，不等于提供或不提供。
- `posted`：Databricks、Palantir、Neuralink 等公司会复用岗位编号，日期可能早于本周期。
- 未披露的信息一律写 `Unknown`。

JD 全文只保存在本机 `data/raw/`，不提交。重新生成：依次运行 `tools/build_jobs.py`、`tools/finalize.py`、`tools/stats.py`。

## 人工记录与导出

- `tools/manual.tsv`：在公开职位页人工阅读后录入的岗位，目前只有 1 条（Meta，LinkedIn 公开页面）。
- `tools/skill_report.py` 生成技能统计页，`tools/build_sheet_import.py` 生成导入 Google Sheets 的工作簿。
- 岗位原文存档在私人 Google Drive 的 Career Research 文件夹，不提交到本仓库。
