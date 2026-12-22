"""Historical intern postings (2025 and 2026 cycles).

The index is an old snapshot of the SimplifyJobs listing file, used for discovery only.
Text comes from the first Internet Archive capture of the employer page after it was posted.
usage: collect_history.py <snapshot.json>   -> data/raw/history.json
"""
import concurrent.futures as cf, collections, csv, datetime, json, sys, urllib.parse
from pathlib import Path
import collect_pages as p

FOCUS = ["Databricks", "ServiceNow", "Adobe", "Amazon", "Google", "Microsoft", "Snowflake"]
CYCLES = ("Summer 2025", "Summer 2026")
ROOT = Path(__file__).resolve().parent.parent

def companies():
    seen = {r["company"] for r in csv.DictReader(open(ROOT / "data/jobs-intern.csv"))}
    return seen | set(FOCUS)

def pick(listing):
    names, got, urls = companies(), collections.defaultdict(list), set()
    for x in sorted(listing, key=lambda x: -x["date_posted"]):
        c, u = x["company_name"].strip(), p.norm(x["url"])
        terms = x.get("terms") or []
        cyc = next((t for t in CYCLES if t in terms), None)
        if c not in names or not cyc or u in urls or not p.us(x) or not p.REL.search(x["title"]) or p.BAD.search(x["title"]):
            continue
        # the Archive refuses or cannot render these hosts, so they are not requested
        if any(k in u for k in ("myworkdayjobs", "metacareers", "careers.microsoft")):
            continue
        if not any(k in u for k in ("greenhouse", "ashbyhq", "lever.co", "amazon.jobs", "google.com", "smartrecruiters", "careers.", "jobs.", "myworkdayjobs")):
            continue
        cap = 10 if c in FOCUS else 4
        if len(got[c, cyc]) < cap:
            urls.add(u); got[c, cyc].append((x, cyc))
    order = sorted(got, key=lambda k: (k[0] not in FOCUS, k[0]))
    return [v for k in order for v in got[k]]

def one(item):
    x, cyc = item
    u = p.norm(x["url"])
    rec = dict(company=x["company_name"].strip(), title=x["title"], loc="; ".join(x["locations"]), cycle=cyc,
               listed=str(datetime.date.fromtimestamp(x["date_posted"])), url=u, degrees=x.get("degrees") or [], sponsorship_index=x.get("sponsorship"))
    try:
        day = datetime.date.fromtimestamp(x["date_posted"]).strftime("%Y%m%d")
        q = "https://web.archive.org/cdx/search/cdx?filter=statuscode:200&output=json&limit=2&from=" + day + "&url=" + urllib.parse.quote(u, safe="")
        rows = json.loads(p.fetch(q, "application/json") or "[]")
        if len(rows) < 2:
            return {**rec, "status": "no archive"}
        ts, orig = rows[1][1], rows[1][2]
        s = p.fetch(f"https://web.archive.org/web/{ts}id_/{orig}")
        title, posted, text = p.parse(u, s)
        rec.update(archive=f"https://web.archive.org/web/{ts}/{orig}", captured=ts[:8], off_title=title, text=text[:20000], status="ok" if len(text) > 900 else "thin page")
        return rec
    except Exception as e:
        return {**rec, "status": f"{type(e).__name__} {getattr(e, 'code', '')}".strip()}

if __name__ == "__main__":
    todo = pick(json.load(open(sys.argv[1])))
    print("todo", len(todo), flush=True)
    out = []
    with cf.ThreadPoolExecutor(3) as ex:
        for i, r in enumerate(ex.map(one, todo), 1):
            out.append(r)
            if i % 20 == 0 or i == len(todo):
                (ROOT / "data/raw/history.json").write_text(json.dumps(out, ensure_ascii=False))
                print(i, collections.Counter(o["status"] for o in out).most_common(5), flush=True)
