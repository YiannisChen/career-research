# 历史周期数据

| 文件 | 内容 |
|---|---|
| snapshots.csv | 用到的每个快照的仓库、提交号、日期、条目数 |
| listings_targets.csv | 目标公司美国软件岗列表（只是元数据） |
| company_cycle.csv / cycle_summary.csv / same_company_panel.csv | 汇总 |
| recovery_log.csv | 每个链接的回收结果与方式 |
| jd_signals.csv / capability_by_cycle.csv | 完整 JD 的词表信号与毕业窗口短句 |
| linkedin_2023_2024_entry.csv | 第三方 LinkedIn 数据集里的入门级软件岗信号，`tools/history/linkedin_datasets.py` |
| browser_jd.csv | 浏览器读到的 13 条，要求为转述 |

来源：[SimplifyJobs/New-Grad-Positions](https://github.com/SimplifyJobs/New-Grad-Positions) 与 [Summer2027-Internships](https://github.com/SimplifyJobs/Summer2027-Internships) 的 `.github/scripts/listings.json` 历史版本，以及各雇主公开招聘页面。

```
git clone --filter=blob:none --no-checkout https://github.com/SimplifyJobs/New-Grad-Positions.git <dir>/SimplifyJobs__New-Grad-Positions
git clone --filter=blob:none --no-checkout https://github.com/SimplifyJobs/Summer2027-Internships.git <dir>/SimplifyJobs__Summer2027-Internships
python3 tools/history/recover.py <dir>
python3 tools/history/analyze.py
python3 tools/history/fetch_jd.py      # 之后可带主机名慢速重试
python3 tools/history/jd_signals.py
```

JD 全文在本机 `data/raw/`，不提交。招聘页随时下架，重跑结果会变少。
