"""Try to recover the JD text of historical target-company listings from the employer's own public pages and ATS APIs.

Usage: python3 tools/history/fetch_jd.py [host ...]
With hosts given, only URLs on those hosts that are not yet recovered are retried, slowly, and merged into the existing log.
Input data/history/listings_targets.csv. Output data/history/recovery_log.csv (one row per URL, committed) and
data/raw/hist_jd.json (JD text, git-ignored). Status: full (JD with requirements read), gone (404 / page no longer holds the job),
refused (403/406/429), unreachable (host not allowed from this environment), unsupported.
No login, no retries against a refusing host beyond the circuit breaker in tools/new_grad/collect.py.
"""
import collections, concurrent.futures as cf, csv, html, json, re, sys, time, urllib.error, urllib.parse as U, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "data" / "history"; RAW = ROOT / "data" / "raw"
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "new_grad")]
import collect as C
B = C.B
def page(url):
    r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 research-client"}), timeout=25)
    return r.geturl(), r.read().decode("utf8", "replace")
def jsonld(body):
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', body, re.S):
        try: d = json.loads(m[1], strict=False)
        except ValueError: continue
        for x in d if isinstance(d, list) else [d]:
            if isinstance(x, dict) and x.get("@type") == "JobPosting":
                return x.get("title", ""), B.strip("\n".join(str(x.get(k) or "") for k in ("description", "responsibilities", "qualifications"))), (x.get("datePosted") or "")[:10]
    return None
def grab(url):
    """-> (method, title, text, official_posted)"""
    p = U.urlparse(url); h = p.netloc; seg = [s for s in p.path.split("/") if s]
    if h in ("amazon.jobs", "www.amazon.jobs"):
        jid = seg[seg.index("jobs") + 1]
        r = json.loads(page("https://www.amazon.jobs/en/search.json?" + U.urlencode({"base_query": jid, "result_limit": 10}))[1])
        j = next((j for j in r["jobs"] if j["id_icims"] == jid), None)
        if not j: raise LookupError("not in search index")
        return "amazon search.json", j["title"], B.strip("\n".join([j.get("description") or "", "Basic qualifications", j.get("basic_qualifications") or "", "Preferred qualifications", j.get("preferred_qualifications") or ""])), j.get("posted_date", "")
    if h.endswith("careers.microsoft.com"):
        jid = seg[-1] if h.startswith("apply") else next(s for s in seg if s.isdigit())
        d = json.loads(page(f"https://apply.careers.microsoft.com/api/pcsx/position_details?position_id={jid}&domain=microsoft.com&hl=en")[1])["data"]
        ts = d.get("postedTs") or d.get("creationTs")
        return "microsoft position_details", d.get("name", ""), B.strip(d.get("jobDescription")), time.strftime("%Y-%m-%d", time.gmtime(ts)) if ts else ""
    if h == "www.google.com":
        jid = re.search(r"results/(\d+)", url)[1]
        _, body = page(url)
        m = re.search(r"<h2[^>]*>([^<]+)</h2>", body); i = body.find("Minimum qualifications:")
        if jid not in body or i < 0 or f"<title>Jobs search" in body: raise LookupError("page no longer holds this job")
        t = re.search(r"<title>(.*?)</title>", body, re.S)[1].split("—")[0].strip()
        if t.lower().startswith(("job search", "search")): raise LookupError("redirected to search")
        return "google job page", html.unescape(t), B.strip(body[i:i + 9000]), ""
    if "greenhouse.io" in h or "lever.co" in h or "ashbyhq.com" in h or "myworkday" in h or "smartrecruiters.com" in h or "oraclecloud.com" in h:
        x = dict(company_name="", url=url, date_posted=0, locations=[], active=False)
        _, r, s = C.fetch_one(x)
        if not r: raise OSError(s if "skipped" not in s else "429 host skipped")
        return "ATS API " + h.split(".")[-2], r["title"], r["text"], r["posted"] if r.get("posted_src") == "official" else ""
    final, body = page(url)
    d = jsonld(body)
    if d: return "page JSON-LD", d[0], d[1], d[2]
    if h == "jobs.apple.com":
        # the job is embedded as escaped JSON in the page's hydration data
        def field(k):
            m = re.search(r'\\"%s\\":\\"((?:(?!\\"[,}]).)*)\\"[,}]' % k, body, re.S)
            return json.loads('"' + json.loads('"' + m[1] + '"') + '"', strict=False) if m else ""
        mq = field("minimumQualifications")
        if not mq: raise LookupError("no qualifications in page")
        text = "\n".join(["Summary", field("jobSummary"), "Responsibilities", field("description"), "Minimum Qualifications", mq, "Preferred Qualifications", field("preferredQualifications")])
        return "apple job page", field("postingTitle"), B.strip(text), ""
    raise NotImplementedError("no JSON-LD")
def classify(e):
    s = f"{type(e).__name__} {e} {getattr(e, 'code', '')}"
    if re.search(r"Tunnel connection failed|URLError", s) and "HTTP Error" not in s: return "unreachable"
    if re.search(r"\b404\b|\b410\b|LookupError|StopIteration|KeyError", s): return "gone"
    if re.search(r"\b(403|406|429)\b|skipped after", s): return "refused"
    if re.search("unsupported|NotImplemented", s): return "unsupported"
    return "error"
def run_host(items, pause=0.6):
    out = []; bad = 0
    for url, row in items:
        rec = dict(url=url, company=row["company"], kind=row["kind"], cycle=row["cycle"], listed_title=row["title"], method="", status="", chars=0, page_title="", official_posted="")
        if bad >= 5: rec.update(status="not tried", method="host refused or unreachable 5 times")
        else:
            try:
                m, t, text, d = grab(url)
                ok = len(text) > 700 and re.search(r"qualif|requirement|experience", text, re.I)
                rec.update(method=m, status="full" if ok else "partial", chars=len(text), page_title=t[:120], official_posted=d); bad = 0
                out.append((rec, text)); time.sleep(pause); continue
            except Exception as e:
                st = classify(e); rec.update(status=st, method=f"{type(e).__name__} {getattr(e, 'code', '')}".strip()[:80])
                bad = bad + 1 if st in ("refused", "unreachable") else 0
        out.append((rec, "")); time.sleep(pause)
    return out
def main():
    urls = {}
    for r in csv.DictReader(open(OUT / "listings_targets.csv")):
        if r["url"].startswith("http"): urls[r["url"]] = r
    old, oldtext, only = {}, {}, set(sys.argv[1:])
    if only:
        old = {r["url"]: r for r in csv.DictReader(open(OUT / "recovery_log.csv"))}
        oldtext = {r["url"]: r["text"] for r in json.loads((RAW / "hist_jd.json").read_text())}
    hosts = collections.defaultdict(list)
    for u, r in sorted(urls.items(), key=lambda kv: kv[1]["first_listed"], reverse=True):
        if not only or (U.urlparse(u).netloc in only and (old.get(u, {}).get("status") not in ("full", "partial", "gone") or ("apple" in u and old[u]["status"] == "full"))): hosts[U.urlparse(u).netloc].append((u, r))
    res = []
    with cf.ThreadPoolExecutor(12) as ex:
        for part in ex.map(lambda v: run_host(v, 4 if only else 0.6), hosts.values()): res += part
    done = {r["url"] for r, _ in res}
    res += [(r, oldtext.get(u, "")) for u, r in old.items() if u not in done]
    with open(OUT / "recovery_log.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0][0])); w.writeheader(); w.writerows(sorted((r for r, _ in res), key=lambda r: (r["company"], r["cycle"], r["url"])))
    (RAW / "hist_jd.json").write_text(json.dumps([dict(r, text=t) for r, t in res if t], ensure_ascii=False))
    c = collections.Counter(r["status"] for r, _ in res); print(len(res), c)
    by = collections.defaultdict(collections.Counter)
    for r, _ in res: by[r["company"]][r["status"]] += 1
    for k, v in sorted(by.items()): print(k, dict(v))
if __name__ == "__main__": main()
