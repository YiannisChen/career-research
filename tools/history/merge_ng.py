"""Merge recovered New Grad JDs into data/jobs-new-grad.csv and apply the shared classification (tools/level.py) to every row.

Usage: python3 tools/history/merge_ng.py   (after build.py, fetch_jd.py, jd_signals.py; safe to run again)
Recovered rows get ids JOB-NG-H###, kept stable through data/history/ng_ids.csv. Deduplication: canonical URL,
then employer requisition id, then (company, normalised title, cycle).
"""
import collections, csv, json, re, sys, html
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; D = ROOT / "data"; H = D / "history"
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "new_grad")]
import build as B, level as LV
J = B.J
def canon(u):
    u = u.split("#")[0]
    u = re.sub(r"[?&](utm[^&]*|ref=[^&]*|mobile=[^&]*|needsRedirect=[^&]*|lever-source[^&]*)", "", u).replace("://www.amazon.jobs", "://amazon.jobs").replace("/en-us/", "/")
    u = re.sub(r"/(apply|application)/?$", "", u)
    m = re.search(r"amazon\.jobs/en/jobs/(\d+)|jobs\.apple\.com/details/([\d-]+)|results/(\d+)|smartrecruiters\.com/[^/]+/(\d+)", u)
    return next(g for g in m.groups() if g) if m else u.rstrip("/").lower()
def reqid(u, ext=""):
    m = re.search(r"_(JR\d+|R\d+)(?:-\d)?$", u.rstrip("/")); return (m[1] if m else ext or "").upper()
def main():
    rows = [r for r in csv.DictReader(open(D / "jobs-new-grad.csv")) if not r["job_id"].startswith("JOB-NG-H")]
    # the same posting reached through two collectors: keep the first id
    seen, uniq = {}, []
    for r in sorted(rows, key=lambda r: r["job_id"]):
        keys = [canon(r["url"])] + ([f"{r['company']}|{reqid(r['url'], r['ext_id'])}"] if reqid(r["url"], r["ext_id"]) not in ("", "UNKNOWN") else [])
        hit = next((seen[k] for k in keys if k in seen), None)
        if hit: print("duplicate removed", r["job_id"], "same posting as", hit, r["company"], r["title"][:60]); continue
        for k in keys: seen[k] = r["job_id"]
        uniq.append(r)
    rows = uniq
    text = {}
    for x in B.load(): text[canon(x["url"])] = x["text"]
    for x in json.loads((D / "raw" / "hist_jd.json").read_text()): text.setdefault(canon(x["url"]), x["text"])
    changed = []
    for r in rows:
        t = J.clean(text.get(canon(r["url"]), "")); lv, y = LV.classify(r["title"], t)
        if t: r["min_years"] = str(y)
        elif r["min_years"] not in ("Unknown", "") and int(r["min_years"]) >= 2 and lv == LV.ENTRY and not LV.NG_WORDS.search(r["title"]): lv = LV.SENIOR
        if r["level_check"] == LV.ENTRY and lv != LV.ENTRY: changed.append((r["job_id"], r["title"][:60], lv)); r["level_check"] = lv
    urls = {canon(r["url"]) for r in rows}; reqs = {(r["company"], reqid(r["url"], r["ext_id"])) for r in rows if reqid(r["url"], r["ext_id"]) not in ("", "UNKNOWN")}
    titles = {(r["company"], B.norm(r["title"]), r["cycle"]): r for r in rows}
    idfile = H / "ng_ids.csv"; ids = {r["key"]: r["job_id"] for r in csv.DictReader(open(idfile))} if idfile.exists() else {}
    listed = {r["url"]: r for r in csv.DictReader(open(H / "listings_targets.csv"))}
    log = {r["url"]: r for r in csv.DictReader(open(H / "recovery_log.csv"))}
    cand = []
    for s in csv.DictReader(open(H / "jd_signals.csv")):
        if s["kind"] != "new_grad": continue
        l = listed.get(s["url"], {}); o = log.get(s["url"], {}); posted = o.get("official_posted", "")
        posted = posted if re.match(r"20\d\d-\d\d-\d\d", posted) else l.get("first_listed", "Unknown")
        cand.append(dict(company=s["company"], title=html.unescape(s["title"]).strip(), url=s["url"], cycle=s["cycle"], loc=l.get("locations", "Unknown"), posted=posted,
            posted_src="official" if posted == o.get("official_posted") else "SimplifyJobs first seen", grad=s["graduation_phrase"] or "Unknown", sponsorship=s["sponsorship"],
            level_check=s["level_check"], min_years=s["min_years"], capabilities="; ".join(k for k in B.CAP if s[k] == "1") or "Unknown", src="recovered: " + s["method"]))
    for b in csv.DictReader(open(H / "browser_jd.csv")):
        if b["kind"] != "new_grad": continue
        title = re.sub(r"_(JR|R)\d+.*$", "", b["url"].rsplit("/", 1)[1]).replace("XMLNAME-", "").replace("---", " - ").replace("--", ", ").replace("-", " ")
        lv, _ = LV.classify(title, b["requirements_paraphrase"])
        cand.append(dict(company=b["company"], title=title, url=b["url"], cycle=b["cycle"], loc="US", posted="Unknown", posted_src="Unknown", grad="Unknown", sponsorship="Unknown",
            level_check=lv, min_years="Unknown", capabilities="Unknown", src="recovered: browser, requirements paraphrased"))
    added, dup = [], 0
    for c in sorted(cand, key=lambda c: (c["company"], c["cycle"], c["title"], c["url"])):
        k, q, t = canon(c["url"]), reqid(c["url"]), (c["company"], B.norm(c["title"]), c["cycle"])
        if k in urls or (q and (c["company"], q) in reqs) or t in titles:
            dup += 1
            if t in titles and titles[t]["job_id"].startswith("JOB-NG-H") and c["loc"] not in titles[t]["loc"]: titles[t]["loc"] = (titles[t]["loc"] + "; " + c["loc"])[:200]
            continue
        key = f"{c['company']}|{B.norm(c['title'])}|{c['cycle']}"
        if key not in ids: ids[key] = f"JOB-NG-H{len(ids) + 1:03d}"
        r = {h: "Unknown" for h in B.H}; r.update(c, job_id=ids[key], level="New Grad", status="Unknown", accessed="2026-12-24", employer_group=B.group(c["company"], ""), hiring="未标注",
            role=J.role(c["title"], ""), degree_group="Unknown", season="未写季节", id_type="企业或官方招聘系统链接")
        urls.add(k); titles[t] = r; added.append(r)
    with open(D / "jobs-new-grad.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=B.H); w.writeheader(); w.writerows(sorted(rows + added, key=lambda o: (o["company"].lower(), o["job_id"])))
    with open(idfile, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["key", "job_id"]); w.writerows(ids.items())
    V = rows + added
    E = [r for r in V if r["level_check"] == LV.ENTRY]; blocked = lambda r: r["sponsorship"] == "不提供" or r["sponsorship"].startswith("限")
    print("changed", changed)
    print("rows", len(V), "companies", len({r["company"] for r in V}), "added", len(added), "duplicates skipped", dup)
    print("levels", collections.Counter(r["level_check"] for r in V))
    for name, S in (("current", [r for r in E if not r["job_id"].startswith("JOB-NG-H")]), ("recovered", [r for r in E if r["job_id"].startswith("JOB-NG-H")]), ("all", E)):
        print(name, "entry", len(S), "companies", len({r["company"] for r in S}), "cycles", sorted(collections.Counter(r["cycle"] for r in S).items()), "sponsor", collections.Counter(r["sponsorship"] for r in S), "not blocked", sum(not blocked(r) for r in S))
if __name__ == "__main__": main()
