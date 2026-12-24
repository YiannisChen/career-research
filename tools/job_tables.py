"""在 research/companies/*.md 的 <!-- jobs:公司名 --> 与 <!-- /jobs --> 之间写入实习岗位表，数据来自 data/jobs-intern.csv。"""
import csv, re, pathlib, collections
J = collections.defaultdict(list)
for r in csv.DictReader(open('data/jobs-intern.csv')): J[r['company']].append(r)
N = collections.Counter(r['company'] for f in ('data/jobs-new-grad.csv',) for r in csv.DictReader(open(f)))
E_ = collections.Counter(r['company'] for r in csv.DictReader(open('data/jobs-experienced-sample.csv')))
c = lambda s: (s or 'Unknown').replace('|', '/').strip()
seen = set()
for p in sorted(pathlib.Path('research/companies').glob('*.md')):
    t = p.read_text()
    def f(m):
        ks = [k.strip() for k in m[1].split(',')]; seen.update(ks)
        rows = [r for k in ks for r in J[k]]
        g = collections.Counter(r['hiring'] for r in rows)
        o = [f"<!-- jobs:{m[1]} -->", f"实习样本 {len(rows)} 份（" + "，".join(f"{k} {v}" for k, v in g.most_common()) + f"）；New Grad {sum(N[k] for k in ks)} 份；有经验岗位对照样本 {sum(E_[k] for k in ks)} 份。", "",
             "| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |", "|---|---|---|---|---|---|---|"]
        o += [f"| {r['job_id']} | [{c(r['title'])[:80]}]({r['url']}) | {c(r['team'])} | {c(r['duty'])} | {c(r['audience'])} | {c(r['cycle'])} | {c(r['status'])} |" for r in rows]
        return "\n".join(o + ["<!-- /jobs -->"])
    n = re.sub(r"<!-- jobs:(.+?) -->.*?<!-- /jobs -->", f, t, flags=re.S)
    if n != t: p.write_text(n)
print("reports cover", len(seen), "companies; missing:", sorted(set(J) - seen))
