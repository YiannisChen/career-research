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

## 更新内容（网站随内容自动生成）

架构只有三层：仓库里的内容（Markdown、CSV、YAML）→ `tools/build_knowledge.py` 生成 `knowledge/index.json` → `website/app/` 在构建时读取。没有数据库，内容只改一处，不在前端代码里写内容。

改完一律运行：

```bash
sh tools/verify.sh          # 重新生成、检查引用和链接、构建网站（需要 Python + PyYAML、Node 22.12+）
sh tools/verify.sh --e2e    # 再跑浏览器测试，改了页面或脚本时用
```

| 要改什么 | 改哪里 | 要点 |
|---|---|---|
| 新增公司 | `knowledge/companies.yaml` 加一行，写 `research/companies/<slug>.md` | 报告照现有公司的四节结构写：要有“怎么赚钱”“谁用，谁付费”“壁垒”“竞争”，测试会查。`industry` 用现有值；`aliases` 是报告里会提到的别名 |
| 公司官网、文档、博客、财务图 | `companies.yaml` 的 `site` `docs` `blog`；`knowledge/financials.yaml` | 财务数字与报告第 1 节一致，两处一起改 |
| 公司图标 | `website/app/public/assets/logos/` 和其中的 `sources.json` | 不放也行，显示首字母 |
| 学习概念 | `knowledge/concepts/<slug>.md`，写作标准见 [knowledge/concepts/README.md](knowledge/concepts/README.md) | 解释只写这一处，别处链接过去 |
| 学习路径与产品前置问题 | `knowledge/paths/<id>.yaml`、`knowledge/product-problems.yaml` | 每个概念至少在一条路径里；同一路径内前置概念排在前面，否则构建失败。概念页里的 ```` ```python ```` 代码会被 `tools/check_concept_code.py` 运行 |
| 新增深度产品 | 复制 `products/_template/`，约定见 [products/](products/README.md) | ID 不与现有重复；`aliases` 写简称。不需要写进 `roadmap.yaml` |
| 业务线和简要产品 | `knowledge/segments.yaml`、`teams.yaml` | 有团队表的公司（如 Amazon），新岗位要归入某个团队 |
| 新增岗位 | `python3 tools/add_job.py level=intern company=... title=... url=...` | 下架就把 CSV 里的 `status` 改为 `Closed`。`role` 沿用现有取值。不要为增量更新重跑快照脚本 |
| 学习资源、分类、快捷入口 | `knowledge/library.yaml` | 删掉一行即删除。`id` 不改（浏览器标记按它记录）。已有资料用 `ref` 引用 |
| 练习任务与四周参考路径 | `knowledge/tasks.yaml`、`exercises/<ID>/`、`knowledge/plan.yaml`、`knowledge/priorities.yaml` | 代码任务要有 starter、test、reference，`tools/check_exercises.py` 检查可解且未预先解出。agent 不得替本人生成 `exercises/workspace/` 或学习记录 |
| 学习计划 | `knowledge/learning-plan.yaml` | `current` 是默认的“继续学习”，`focus` 是分类的当前重点 |
| 学习进度 | `knowledge/progress.yaml`（本人填）和浏览器 localStorage | agent 不代填 |
| Strategy | `CAREER-THESIS.md` 和简版 `knowledge/strategy.yaml` | 两处一起改；简版里的百分比必须能在 Thesis 找到 |

新增一个研究长文页面是唯一常见的要改代码的情况：在 `website/app/src/lib/markdown.ts` 的 `RESEARCH` 加一行。

公司与产品研究：先读同类的一篇现有报告，照它的结构和来源写法写，再运行校验。招聘页和链接会过期，写明查看日期。

CI（`.github/workflows/check.yml`）在 PR 和 main 上运行 `verify.sh --ci --e2e`，不部署。以后自动部署时，在它后面加一个只在 main 上运行、发布 `website/app/dist/` 的 job（现在用本机脚本发布，见下节）。

## 部署

`sh tools/deploy.sh` 发布，`sh tools/deploy.sh rollback` 回滚。网络、Cloudflare 设置和公开范围见 [deploy/README.md](deploy/README.md)。不要让任何东西监听服务器的 443；服务器地址不写进仓库。个人文档是否上网站由 `knowledge/publish.yaml` 决定，agent 不得自行放开。

## 规则

- 正文用中文，技术术语保留英文。区分事实、第三方、自述与推断；没有来源写 `Unknown`。
- 有经验岗位的要求不等于实习要求。JD 词表命中率不等于录用门槛。
- 仓库是公开的：不写个人敏感信息，不提交 JD 全文（只放在被忽略的 `data/raw/`）。
- `research/archive/` 是历史快照，不更新、不当作现行建议引用。
- 不修改这两份事前冻结的文件：[决策日志](research/career-strategy/2026-12-24-us-masters-decision-journal.md)、[评审标准](research/market-trends/cycle-intelligence-benchmark.md)。
- `knowledge/progress.yaml` 只由本人填写；agent 不得把任何 Lab 或能力标为本人已掌握。
- `docs/` 里的统计数字描述 2026-12-24 快照；之后新增的岗位只进网站，不改这些数字。
- 带 `<!-- knowledge:... -->` 标记的表格是生成的，改 `knowledge/*.yaml` 而不是改表。
- ID 前缀：`CO-` 公司，`PRD-` 产品，`JOB-` 岗位，`CAP-`/`SKL-` 能力与技能，`INT-` 面试记录，`PRJ-` 项目，`PROB-` 业务问题，`RES-`/`EXP-`/`LAB-` 资源、体验、实验。`docs/` 中 T1–T6 是代表岗位，M0–M5 是项目里程碑。

## 单项检查（`verify.sh` 已包含前四项）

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
