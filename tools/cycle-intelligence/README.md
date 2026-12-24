# Career Cycle Intelligence：运行说明

Python 3.13，依赖见 `requirements.txt`。在本目录执行：

```bash
pip install -r requirements.txt
bash run_all.sh            # 联网重新下载，再跑全部步骤，约 5 分钟
bash run_all.sh --offline  # 只用仓库内的 observations.csv 重算回测，约 1 分钟，结果写到临时目录，不覆盖正式结果
```

| 脚本 | 作用 | 输出 |
|---|---|---|
| `series.py` | 序列清单：口径、频率、发布滞后、能否入库 | 无 |
| `fetch_data.py` | 下载 FRED、ALFRED、Indeed、SEP | `data/raw/cycle-intelligence/`（不入库） |
| `build_panel.py` | 对齐为月度 panel，检查 SEP 历史误差 | `observations.csv`、`series_dictionary.csv`、`sep_track_record.csv` |
| `backtest.py` | 滞后相关、事件窗、样本外、结构断点、信号规则、实时数据复核 | `lag_results.csv` 等 7 个结果表 |
| `cohort_model.py` | 国际研究生入学、毕业、OPT 存量情景 | `cohort_*.csv` |
| `grad_window.py` | 岗位毕业窗口与本人毕业时间对照 | `grad_window_check.csv` |
| `fetch_company.py` | 下载 27 家公司的 SEC XBRL，取 10-K 首次披露值 | `company_annual.csv` |
| `company_panel.py` | 公司与行业需求指标：回归、样本外、营收与员工脱钩 | `company_*.csv`、`industry_*.csv` |
| `cost_model.py` | 留学净投入敏感性，输入在 `cost_inputs.csv` | `cost_scenarios.csv`、`cost_sensitivity.csv`、`cost_grid.csv` |
| `supply_segments.py` | CS 毕业生分段推算，到 2029/30 | `supply_segments.csv` |
| `transmission.py` | 四次周期的转折时间、VC 相关、当前位置 | `transmission_*.csv`、`vc_payroll_corr.csv` |
| `eligibility.py` | 逐岗位六道条件。需要 `data/raw/board_*.json`（`python3 tools/collect_boards.py`），否则保留已提交的结果 | `eligibility.csv`、`eligibility_summary.csv` |
| `sectors.py` | 行业、角色与级别分类，同样需要岗位全文 | `sector_roles_*.csv` |
| `listings.py` | SimplifyJobs 历史快照的占比、同公司比较、节奏、地区。取数命令写在脚本开头 | `listing_*.csv` |
| `us_geo.py` | 判断岗位地点是否在美国，供 `eligibility.py`、`sectors.py`、`listings.py` 使用 | 无 |
| `check_reports.py` | 核对报告引用的数字与结果表，并检查内部链接 | 终端 |
| `make_charts.py` | 17 张图，需要一种中文字体 | `research/market-trends/cycle-intelligence/charts/` |
| `test_cycle.py` | 滞后符号、无未来数据泄漏、手工核对数值、表间引用、美国地点过滤 | 终端 |

联网需要的域名：fred.stlouisfed.org、alfred.stlouisfed.org、raw.githubusercontent.com、www.federalreserve.gov、data.sec.gov。

`source_manifest.csv`、`forecasts.csv`、`cohort_inputs.csv`、`signal_cards.csv`、`company_headcount.csv`、`cost_inputs.csv`、`vc_annual.csv`、`nace_projections.csv`、`company_sectors.csv`、`leading_indicators.csv` 是人工核对后录入的表，脚本不会覆盖。Moody's 利差有版权，只在本机缓存，离线模式会跳过用到它的模型。重新下载会得到新的修订版数据，数值可能与报告略有出入；报告对应 2026-12-23 的版本。

## 运行记录

| 日期 | 内容 | 结果 |
|---|---|---|
| 2026-12-23 | `run_all.sh` 完整运行 | 101 / 101 个文件下载成功，4 组检查通过，用时 3 分 32 秒，重跑后结果表与前一次完全一致 |
| 2026-12-23 | 加入公司与成本模块后完整运行 | 105 / 105 个宏观文件和 28 / 28 个 SEC 文件下载成功，6 组检查通过，4 分 23 秒，原有结果表没有变化 |
| 2026-12-23 | `run_all.sh --offline` | 完成，40 秒。因不含 Baa 利差模型，共同样本多 1 个月，RMSE 与正式结果有小幅差异（多数小于 0.06） |
| 2026-12-23 | Phase 2 完整重跑（各步骤并行执行） | 109 / 109 个宏观文件下载成功，7 组检查通过，约 3 分 43 秒，重跑后全部结果表与图没有变化。岗位接口多数 Workday 雇主返回 429 |
| 2026-12-23 | 合并前 QA：修复美国地点过滤后重跑 `eligibility.py`、`sectors.py`、`listings.py`、`make_charts.py` 与检查 | 8 组检查通过，51 / 51 处报告数字与表一致，内部链接无失效。宏观与公司模块没有改动，未重跑 |
