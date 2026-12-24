# New Grad 数据与证据

| 文件 | 内容 |
|---|---|
| [../jobs-new-grad.csv](../jobs-new-grad.csv) | 246 条 New Grad / Early Career 记录：当前快照 180 条（原 35 条保留原编号）加历史回收 66 条（编号 JOB-NG-H*）。分级规则见 `tools/level.py` |
| [level_comparison.csv](level_comparison.csv) | 三个级别的能力与技能词表出现率 |
| [conversion_evidence.csv](conversion_evidence.csv) | 转正相关证据，区分来源类型 |
| [candidate_evidence.csv](candidate_evidence.csv) | 71 条去标识的候选人记录 |

## jobs-new-grad.csv 新增字段

- `level_check`：真实入门级、研究 / PhD 倾向、非软件工程主线、面向客户部署岗、标题像初级要求有经验。**分析时只用“真实入门级”。**
- `min_years`：要求段落里写到的最低年限。
- `capabilities`：正文词表匹配。
- `product`、`theme`：人工根据标题与摘录归类，可能有误。
- `interview_evidence`：公司级证据指向，不代表该岗位的流程。
- `hiring`、`team` 多为未标注或招聘系统部门名。
- `posted_src`：official 为招聘系统日期；SimplifyJobs first seen 为首次收录日。
- `sponsorship`、`grad` 只反映原文；Unknown 不等于可以或不可以。

此前 35 条中本轮未重新抓到的，保留原访问日期与状态，没有复核是否仍在招。

## 重新生成

```
python3 tools/collect_boards.py
for s in boards amazon workday simplify; do python3 tools/new_grad/collect.py $s; done
python3 tools/new_grad/build.py      # 需要 tools/new_grad/labels.tsv 与 browser.tsv
python3 tools/new_grad/compare.py
python3 tools/history/merge_ng.py    # 合并历史回收的 New Grad，去重并套用统一分级
python3 tools/tests/test_level.py
```

JD 全文只在本机 `data/raw/`，不提交。招聘板内容每天变化，重跑结果不会完全一致。`labels.tsv` 按 URL 对应，新岗位需要人工补标后才会进入表格。
