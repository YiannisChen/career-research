"""Collect postings from public job-board APIs (Greenhouse, Ashby, Lever, Workday, SmartRecruiters).

Raw text goes to data/raw/ (git-ignored). No login, no personal data in requests.
"""
import concurrent.futures as cf, html, json, re, sys, threading, time, urllib.request, urllib.error, collections
from pathlib import Path
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
UA = "Mozilla/5.0 (compatible; job-research-client)"
SEM = collections.defaultdict(lambda: threading.Semaphore(5))

def get(url, body=None, timeout=25):
    host = url.split("/")[2]
    with SEM[host]:
        for i in range(2):
            try:
                req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                    headers={"User-Agent": UA, "Accept": "application/json", **({"Content-Type": "application/json"} if body else {})})
                return json.loads(urllib.request.urlopen(req, timeout=timeout).read())
            except urllib.error.HTTPError as e:
                if e.code != 503 or i: raise
            except (TimeoutError, OSError):
                if i: raise
            time.sleep(2)

def strip(s):
    s = html.unescape(html.unescape(s or ""))
    s = re.sub(r"<(br|/p|/li|/h\d|/div)[^>]*>", "\n", s); s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t\xa0]+", " ", s)).strip()

def greenhouse(t):
    return [dict(id=str(j["id"]), title=j["title"], loc=j["location"]["name"], posted=(j.get("first_published") or "")[:10], updated=(j.get("updated_at") or "")[:10],
        team="; ".join(d["name"] for d in j.get("departments", [])), url=j["absolute_url"], text=strip(j.get("content")))
        for j in get(f"https://boards-api.greenhouse.io/v1/boards/{t}/jobs?content=true")["jobs"]]
def ashby(t):
    return [dict(id=j["id"], title=j["title"], loc="; ".join([j["location"]] + [x["location"] for x in j.get("secondaryLocations", [])]), posted=(j.get("publishedAt") or "")[:10], updated="",
        team=j.get("team") or j.get("department") or "", url=j["jobUrl"], text=j.get("descriptionPlain") or strip(j.get("descriptionHtml")))
        for j in get(f"https://api.ashbyhq.com/posting-api/job-board/{t}")["jobs"]]
def lever(t):
    out = []
    for j in get(f"https://api.lever.co/v0/postings/{t}?mode=json"):
        c = j.get("categories", {})
        out.append(dict(id=j["id"], title=j["text"], loc="; ".join(c.get("allLocations") or [c.get("location") or ""]), posted=time.strftime("%Y-%m-%d", time.gmtime(j["createdAt"]/1000)), updated="",
            team=c.get("team") or "", url=j["hostedUrl"], text=j.get("descriptionPlain", "") + "\n" + "\n".join(l["text"] + "\n" + strip(l["content"]) for l in j.get("lists", [])) + "\n" + j.get("additionalPlain", "")))
    return out
KW = re.compile(r"intern\b|internship|co-?op|new grad|university grad|graduate|early career|student", re.I)
def workday(t):
    host, tenant, site = t.split("|"); base = f"https://{host}/wday/cxs/{tenant}/{site}"; seen = {}
    for q in ("intern software", "intern machine learning", "software new grad", "internship"):
        for off in range(0, 100, 20):
            r = get(base + "/jobs", {"appliedFacets": {}, "limit": 20, "offset": off, "searchText": q})
            for p in r.get("jobPostings", []):
                if p.get("title") and KW.search(p["title"]): seen[p["externalPath"]] = p
            if len(r.get("jobPostings", [])) < 20: break
    def one(path):
        try: i = get(base + path)["jobPostingInfo"]
        except Exception: return None
        return dict(id=i.get("jobReqId"), title=i["title"], loc="; ".join([i.get("location") or ""] + (i.get("additionalLocations") or [])), posted=i.get("startDate") or "", updated="",
            team="", url=i.get("externalUrl"), text=strip(i.get("jobDescription")), country=(i.get("country") or {}).get("descriptor", ""))
    with cf.ThreadPoolExecutor(5) as ex: return [x for x in ex.map(one, seen) if x]
def smart(t):
    L = []
    for q in ("intern", "new grad", "software engineer"):
        L += get(f"https://api.smartrecruiters.com/v1/companies/{t}/postings?limit=100&country=us&q={q.replace(' ', '%20')}")["content"]
    def one(j):
        try: d = get(f"https://api.smartrecruiters.com/v1/companies/{t}/postings/{j['id']}")
        except Exception: return None
        return dict(id=j.get("refNumber") or j["id"], title=j["name"], loc=j["location"].get("fullLocation") or j["location"].get("city", ""), posted=j["releasedDate"][:10], updated="", team=(j.get("department") or {}).get("label", ""),
            url=d.get("postingUrl"), text=strip("\n".join((s.get("title") or "") + "\n" + (s.get("text") or "") for s in d["jobAd"]["sections"].values() if isinstance(s, dict))))
    with cf.ThreadPoolExecutor(5) as ex: return [x for x in ex.map(one, {j["id"]: j for j in L}.values()) if x]

def run(item):
    company, ats, token = item
    try:
        jobs = globals()[ats](token)
        for j in jobs: j.update(company=company, ats=ats)
        (RAW / f"board_{re.sub(r'[^A-Za-z0-9]+', '_', company)}.json").write_text(json.dumps(jobs, ensure_ascii=False))
        return company, ats, token, len(jobs), sum(bool(re.search(r"\bintern(ship)?\b|co-?op", j["title"], re.I)) for j in jobs), "ok"
    except Exception as e:
        return company, ats, token, 0, 0, f"{type(e).__name__} {getattr(e, 'code', '')}"

if __name__ == "__main__":
    items = [l.split("\t") for l in (Path(__file__).parent / "boards.tsv").read_text().strip().splitlines()]
    if len(sys.argv) > 1: items = [i for i in items if i[0] in sys.argv[1:]]
    with cf.ThreadPoolExecutor(24) as ex:
        res = sorted(ex.map(run, items))
    for r in res: print("\t".join(map(str, r)))
