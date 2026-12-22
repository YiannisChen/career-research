"""Fetch specific closed or archived postings from third-party mirrors listed in tools/mirrors.tsv (company, url)."""
import concurrent.futures as cf, json
from pathlib import Path
import collect_pages as p
L = [l.split("\t") for l in (Path(__file__).parent / "mirrors.tsv").read_text().strip().splitlines()]
def one(a):
    c, u = a
    try:
        t, d, x = p.parse(u, p.fetch(u)); return dict(company=c, title=t, off_title=t, url=u, posted=d, posted_src="mirror" if d else "Unknown", text=x[:20000], status="ok" if len(x) > 700 else "thin page", loc="", ats=u.split("/")[2], id=u.rstrip("/").split("/")[-1][:40], team="", mirror=True)
    except Exception as e: return dict(company=c, url=u, title="", status=f"{type(e).__name__} {getattr(e, 'code', '')}")
with cf.ThreadPoolExecutor(12) as ex: R = list(ex.map(one, L))
(p.RAW / "pages_mirror.json").write_text(json.dumps(R, ensure_ascii=False))
for r in R: print(r["company"], r["status"], (r["title"] or "")[:80], len(r.get("text", "")), r.get("posted"), r["url"][:70])
