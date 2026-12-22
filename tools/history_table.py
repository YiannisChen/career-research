"""2026 周期岗位对照：存档页面里的历史 JD，加上主样本里标明 2026 的岗位。"""
import collections, csv, json, re, importlib.util
from pathlib import Path
R = Path(__file__).resolve().parent.parent
s = importlib.util.spec_from_file_location("b", R / "tools/build_jobs.py"); b = importlib.util.module_from_spec(s); s.loader.exec_module(b)
main = list(csv.DictReader(open(R / "data/jobs-intern.csv")))
seen, rows = set(), []
for r in json.loads((R / "data/raw/history.json").read_text()):
    t = r.get("text") or ""
    if r.get("status") != "ok" or not re.search(r"qualif|requirement|you.ll|you will|responsib|pursuing", t, re.I) or re.search(r"no longer (available|accepting)|job (is )?not found|no longer open", t[:2500], re.I):
        continue
    key = (r["company"], r["title"].lower(), len(t))
    if key in seen or any(m["url"].rstrip("/") == r["url"] for m in main):
        continue
    seen.add(key)
    title = r.get("off_title") or r["title"]
    body = b.job_text(b.clean(t))[0]
    aud = b.aud(title, t)[0] or "Unknown"
    rows.append(dict(company=r["company"], title=r["title"], cycle=r["cycle"], role=b.role(r["title"], t), audience=aud, sponsorship=b.spon(t)[0],
                     skills="; ".join(k for k, p in b.SK.items() if p.search(body)), captured=r["captured"], url=r["archive"]))
with open(R / "data/jobs-intern-2026-archive.csv", "w", newline="") as h:
    w = csv.DictWriter(h, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
old = rows + [m for m in main if "2026" in m["cycle"]]
new = [m for m in main if "2027" in m["cycle"]]
def keep(L): return [x for x in L if x["audience"] != "PhD" and not x["role"].startswith(("Research", "Data Science"))]
O, N = keep(old), keep(new)
print("archive", len(rows), "2026 all", len(old), "core", len(O), len({x["company"] for x in O}), "| 2027 core", len(N), len({x["company"] for x in N}))
for k in ["Python", "C++", "Java", "ML fundamentals", "LLM / GenAI", "Agents / tool use", "AI coding tools", "Distributed systems", "Observability / reliability", "Testing / code quality", "Data structures & algorithms"]:
    f = lambda L: f"{round(100 * sum(k in x['skills'].split('; ') for x in L) / len(L))}%"
    print(f"| {k} | {f(O)} | {f(N)} |")
for n, L in (("2026", O), ("2027", N)):
    print(n, collections.Counter(x["audience"] for x in L).most_common(), collections.Counter(x["sponsorship"] for x in L).most_common(4))
