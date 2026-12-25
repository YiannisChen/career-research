# 给 AI agent 与维护者

## 先读什么

1. [README.md](README.md)：目标、结论、下一步。
2. [CAREER-THESIS.md](CAREER-THESIS.md) 与 `docs/00` 到 `docs/06`：**当前结论的唯一来源。** Thesis 管决策逻辑，`docs/` 管执行细节；与其他文件冲突时以它们为准。
3. [research/README.md](research/README.md)：按问题查证据。不要通读，按索引取用。

| 任务 | 去哪里 |
|---|---|
| 回答“目标、岗位、项目、时间” | `docs/` |
| 按 ID 查岗位、产品、能力、资源之间的关系 | [knowledge/](knowledge/README.md)，整合版是 `knowledge/index.json` |
| 做网站（设计、数据映射、开发计划） | [website/](website/README.md) |
| 查某个产品、做 Lab | [products/](products/README.md)，约定见该页 |
| 查某家公司 | `research/companies/<公司>.md` |
| 查某个岗位 | 用 `job_id` 在 `data/jobs-*.csv` 查，再开 `url` |
| 核对代表 JD | [复核记录](research/sources/representative-jds-2026-12-24.md) |
| 查宏观数字的来源 | `data/cycle-intelligence/source_manifest.csv` |

## 规则

- 正文用中文，技术术语保留英文。区分事实、第三方、自述与推断；没有来源写 `Unknown`。
- 有经验岗位的要求不等于实习要求。JD 词表命中率不等于录用门槛。
- 仓库是公开的：不写个人敏感信息，不提交 JD 全文（只放在被忽略的 `data/raw/`）。
- `research/archive/` 是历史快照，不更新、不当作现行建议引用。
- 不修改这两份事前冻结的文件：[决策日志](research/career-strategy/2026-12-24-us-masters-decision-journal.md)、[评审标准](research/market-trends/cycle-intelligence-benchmark.md)。
- `knowledge/progress.yaml` 只由本人填写；agent 不得把任何 Lab 或能力标为本人已掌握。
- 带 `<!-- knowledge:... -->` 标记的表格是生成的，改 `knowledge/*.yaml` 而不是改表。
- ID 前缀：`CO-` 公司，`PRD-` 产品，`JOB-` 岗位，`CAP-`/`SKL-` 能力与技能，`INT-` 面试记录，`PRJ-` 项目，`PROB-` 业务问题，`RES-`/`EXP-`/`LAB-` 资源、体验、实验。`docs/` 中 T1–T6 是代表岗位，M0–M5 是项目里程碑。

## 检查（不联网，改动后运行）

```bash
python3 tools/check_docs.py                 # 全仓链接、docs 中的岗位编号与统计数字、冻结文件
python3 tools/tests/test_level.py           # 岗位分级规则
python3 tools/check_products.py             # 产品 metadata 与资源表（需要 PyYAML）
python3 tools/build_knowledge.py            # 知识数据层引用与生成的表格；改数据后加 --write
pip install -r tools/cycle-intelligence/requirements.txt
cd tools/cycle-intelligence && python3 check_reports.py && python3 test_cycle.py
```

## 重新生成数据（在仓库根目录运行）

| 数据 | 脚本 |
|---|---|
| 实习与对照岗位 | `tools/build_jobs.py`、`finalize.py`、`stats.py`、`skill_report.py`、`job_tables.py`，依次运行；前两步需要本机 `data/raw/` |
| New Grad | [data/new-grad/README.md](data/new-grad/README.md) |
| 历史周期 | [data/history/README.md](data/history/README.md) |
| 宏观周期 | [tools/cycle-intelligence/README.md](tools/cycle-intelligence/README.md) |
| Google Sheets 导入文件 | `tools/build_sheet_import.py <输出路径>` |

招聘页会下架，重跑结果不会与已提交的数据完全一致。
