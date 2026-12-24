"""把 SEC XBRL 摘要写成 research/sources/sec-financials.md。用法: sec_table.py facts.json"""
import json, sys, pathlib
d = json.load(open(sys.argv[1])); SKIP = {'COF', 'AFRM'}
b = lambda v: f"${v/1e9:,.2f}B"
o = ["# 上市公司财务数据（SEC XBRL）", "",
 "取数日期 2026-12-22，来源 `data.sec.gov` 的 companyfacts。表内为财报原始标签的机器读取结果，同比由脚本计算。",
 "没有列出的公司：NVIDIA 本次重取超时，报告中使用已记录的季度值；Affirm 和 Capital One 的营收标签口径不一致，已排除。", "",
 "| Ticker | 公司 | 最近财年截止 | 财年营收 | 同比 | 最近季度截止 | 季度营收 | 同比 | 季度营业利润 | 申报号 |", "|---|---|---|---|---|---|---|---|---|---|"]
for t, v in sorted(d.items()):
    if t in SKIP or not isinstance(v, dict) or 'Q' not in v: continue
    f, q, oi = v.get('FY') or {}, v['Q'], v.get('OIQ') or {}
    o.append(f"| {t} | {v['name']} | {f.get('end','Unknown')} | {b(f['val']) if f else 'Unknown'} | {f.get('yoy','Unknown')}% | {q['end']} | {b(q['val'])} | {q['yoy']}% | {b(oi['val']) if oi and oi['end']==q['end'] else 'Unknown'} | {q['form']} {q['accn']} |")
pathlib.Path('research/sources/sec-financials.md').write_text("\n".join(o)+"\n"); print(len(o)-6)
