"""Collect New Grad / Early Career engineering postings from public official sources.

Usage: python3 tools/new_grad/collect.py boards|amazon|workday|simplify
Raw text goes to data/raw/ng_<source>.json (git-ignored). No login, no personal data in requests.
"""
import concurrent.futures as cf, datetime, html, json, re, sys, time, urllib.parse as U, urllib.request, urllib.error, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; RAW = ROOT / "data" / "raw"; RAW.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT / "tools")); import collect_boards as B
UA = B.UA
NG = re.compile(r"new.?grad|new college|university grad|college grad|\bgraduates?\b|early.?career|entry.level|recent grad|\bcampus\b|\b(engineer|developer|SDE)[ -]+(I|1)\b|\bAMTS\b|associate (software|member of technical)|20(25|26|27)\b", re.I)
TECH = re.compile(r"software|\bSWE\b|\bSDE\b|back.?end|full.?stack|front.?end|machine learning|\bML\b|\bAI\b|platform|infrastructure|data engineer|developer|distributed|cloud|systems? (software )?engineer|site reliability|production engineer|application.{0,3}engineer|member of technical staff|programmer|compiler|database", re.I)
OUT = re.compile(r"\bintern(ship)?\b|co-?op|apprentice|\bsenior\b|\bsr\.?\b|\bstaff\b|principal|\bmanager\b|\bdirector\b|\blead\b|\bsales\b|recruit|hardware|mechanical|electrical|\bASIC\b|\bFPGA\b|silicon|\bII\b|\bIII\b|designer|technician|support engineer|analyst|consultant|marketing|solutions? (engineer|architect)", re.I)

def keep(title): return bool(TECH.search(title) and NG.search(title) and not OUT.search(title))

DEAD = collections.Counter()  # consecutive failures per host; a host that keeps refusing is left alone
def req(url, body=None, headers=None, timeout=15, tries=2):
    host = url.split("/")[2]
    if DEAD[host] >= 6: raise OSError("host skipped after repeated refusals")
    for i in range(tries):
        try:
            r = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                headers={"User-Agent": UA, "Accept": "application/json", "Content-Type": "application/json", **(headers or {})})
            out = urllib.request.urlopen(r, timeout=timeout).read().decode("utf8", "replace"); DEAD[host] = 0; return out
        except urllib.error.HTTPError as e:
            if e.code in (403, 429): DEAD[host] += 1
            if e.code not in (429, 503) or i == tries - 1: raise
        except (TimeoutError, OSError) as e:
            if "403" in str(e) or i == tries - 1: DEAD[host] += 6 if "403" in str(e) else 1; raise
        time.sleep(3)
def jget(url, **k): return json.loads(req(url, **k))
def save(name, rows):
    (RAW / f"ng_{name}.json").write_text(json.dumps(rows, ensure_ascii=False)); print(name, len(rows), "postings", len({r["company"] for r in rows}), "companies")

def boards():
    out = []
    for f in sorted(RAW.glob("board_*.json")):
        for j in json.loads(f.read_text()):
            if keep(j["title"]): out.append(dict(company=j["company"], id=j["id"], title=j["title"], loc=j["loc"], posted=j["posted"], url=j["url"], text=j["text"], team=j["team"], src="official API", status="Open"))
    save("boards", out)

def amazon():
    seen = {}
    for q in ("software development engineer 2027", "software development engineer 2026", "software dev engineer graduate", "software development engineer early career", "software development engineer I", "applied AI engineer graduate", "machine learning engineer graduate"):
        for off in (0, 100):
            r = jget("https://www.amazon.jobs/en/search.json?" + U.urlencode({"base_query": q, "result_limit": 100, "offset": off, "normalized_country_code[]": "USA"}))
            for j in r["jobs"]:
                t = j["title"]
                if not (keep(t) or re.search(r"(software (development|dev\.?) engineer).*(20\d\d|graduate|early)", t, re.I)) or OUT.search(t): continue
                text = "\n".join(B.strip(x) for x in (j.get("description"), "Basic qualifications", j.get("basic_qualifications"), "Preferred qualifications", j.get("preferred_qualifications")) if x)
                d = datetime.datetime.strptime(j["posted_date"], "%B %d, %Y").date().isoformat()
                seen[j["id_icims"]] = dict(company="Amazon", id=j["id_icims"], title=t, loc=j.get("normalized_location") or j.get("location"), posted=d, url="https://www.amazon.jobs" + j["job_path"], text=text, team=j.get("business_category") or j.get("job_category") or "", src="official API", status="Open")
            time.sleep(1)
    save("amazon", list(seen.values()))

WD = [("NVIDIA", "nvidia.wd5", "nvidia", "NVIDIAExternalCareerSite"), ("Salesforce", "salesforce.wd12", "salesforce", "External_Career_Site"), ("Salesforce", "salesforce.wd12", "salesforce", "Futureforce_NewGradRoles"), ("Adobe", "adobe.wd5", "adobe", "external_university"), ("Adobe", "adobe.wd5", "adobe", "external_experienced"),
      ("Capital One", "capitalone.wd12", "capitalone", "Capital_One"), ("Visa", "visa.wd5", "visa", "Visa"), ("Mastercard", "mastercard.wd1", "mastercard", "CorporateCareers"), ("PayPal", "paypal.wd1", "paypal", "jobs"), ("Intel", "intel.wd1", "intel", "External"), ("Cisco", "cisco.wd5", "cisco", "Cisco_Careers"), ("CrowdStrike", "crowdstrike.wd5", "crowdstrike", "crowdstrikecareers"), ("Autodesk", "autodesk.wd1", "autodesk", "Ext"), ("Snap", "snapchat.wd1", "snapchat", "snap"), ("Walmart", "walmart.wd5", "walmart", "WalmartExternal")]
def wd_detail(url):
    """Workday public job page -> JSON detail."""
    p = U.urlparse(url); seg = [s for s in p.path.split("/") if s]
    if re.match(r"^[a-z]{2}-[A-Z]{2}$", seg[0]): seg = seg[1:]
    if p.netloc.endswith("myworkdaysite.com"): tenant, site, rest = seg[1], seg[2], seg[3:]
    else: tenant, site, rest = p.netloc.split(".")[0], seg[0], seg[1:]
    if rest[-1] in ("apply", "autofillWithResume"): rest = rest[:-1]
    return jget(f"https://{p.netloc}/wday/cxs/{tenant}/{site}/{'/'.join(rest)}")["jobPostingInfo"]
def wd_row(company, i, url):
    return dict(company=company, id=i.get("jobReqId"), title=i["title"], loc="; ".join([i.get("location") or ""] + (i.get("additionalLocations") or [])), posted=i.get("startDate") or "", url=i.get("externalUrl") or url, text=B.strip(i.get("jobDescription")), team="", src="official API", status="Open")
def workday(only=("NVIDIA","Adobe")):
    seen = {}
    for company, host, tenant, site in [w for w in WD if w[0] in only]:
        base = f"https://{host}.myworkdayjobs.com/wday/cxs/{tenant}/{site}"; paths = set()
        try:
            for q in ("new college grad software", "software engineer 2027", "software engineer early career", "university graduate engineer"):
                for off in range(0, 60, 20):
                    r = jget(base + "/jobs", body={"appliedFacets": {}, "limit": 20, "offset": off, "searchText": q}); time.sleep(2)
                    paths |= {p["externalPath"] for p in r.get("jobPostings", []) if p.get("title") and keep(p["title"])}
                    if len(r.get("jobPostings", [])) < 20: break
            for p in sorted(paths):
                try: row = wd_row(company, jget(base + p)["jobPostingInfo"], p); seen[(company, row["id"])] = row
                except Exception as e: print("detail", company, p, e)
                time.sleep(1.5)
            print(company, site, len(paths), flush=True)
        except Exception as e: print(company, site, type(e).__name__, getattr(e, "code", ""), flush=True)
        time.sleep(3)
    save("workday", list(seen.values()))

# SimplifyJobs keeps a public history of New Grad listings (2024-07 onward used here); it is a discovery index, the JD text is read from the employer's own system.
SJ = "https://raw.githubusercontent.com/SimplifyJobs/New-Grad-Positions/dev/.github/scripts/listings.json"
def fetch_one(x):
    u = x["url"].split("?utm")[0]; p = U.urlparse(u); h = p.netloc; seg = [s for s in p.path.split("/") if s]; co = x["company_name"]
    base = dict(company=co, url=u, src="official API", posted=datetime.date.fromtimestamp(x["date_posted"]).isoformat(), posted_src="SimplifyJobs first seen", loc="; ".join(x["locations"]), team="",
        sj_sponsorship=x.get("sponsorship"), sj_degrees=x.get("degrees"), sj_active=x["active"])
    try:
        if "greenhouse.io" in h:
            q = dict(U.parse_qsl(p.query)); board, jid = (q.get("for"), q.get("token")) if "embed" in p.path else (seg[0], seg[-1])
            j = jget(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs/{jid}")
            base.update(id=str(jid), title=j["title"], text=B.strip(j["content"]), posted=(j.get("first_published") or base["posted"])[:10], posted_src="official")
        elif "lever.co" in h:
            j = jget(f"https://api.lever.co/v0/postings/{seg[0]}/{seg[1]}")
            base.update(id=j["id"], title=j["text"], text=j.get("descriptionPlain", "") + "\n" + "\n".join(l["text"] + "\n" + B.strip(l["content"]) for l in j.get("lists", [])) + "\n" + j.get("additionalPlain", ""))
        elif "ashbyhq.com" in h:
            j = next(j for j in ashby_board(seg[0]) if j["id"] == seg[1])
            base.update(id=j["id"], title=j["title"], text=j["text"], posted=j["posted"], posted_src="official", team=j["team"])
        elif "myworkday" in h:
            i = wd_detail(u); r = wd_row(co, i, u); base.update(id=r["id"], title=r["title"], text=r["text"], loc=r["loc"], posted=r["posted"] or base["posted"], posted_src="official" if r["posted"] else base["posted_src"])
        elif "smartrecruiters.com" in h:
            jid = seg[1].split("-")[0]; d = jget(f"https://api.smartrecruiters.com/v1/companies/{seg[0]}/postings/{jid}")
            base.update(id=jid, title=d["name"], posted=d["releasedDate"][:10], posted_src="official", text=B.strip("\n".join((s.get("title") or "") + "\n" + (s.get("text") or "") for s in d["jobAd"]["sections"].values() if isinstance(s, dict))))
        elif "oraclecloud.com" in h:
            site, jid = seg[seg.index("sites") + 1], seg[-1]
            d = jget(f"https://{h}/hcmRestApi/resources/latest/recruitingCEJobRequisitionDetails?expand=all&onlyData=true&finder=ById;Id=%22{jid}%22,siteNumber={site}")["items"][0]
            base.update(id=jid, title=d["Title"], posted=(d.get("ExternalPostedStartDate") or base["posted"])[:10], posted_src="official",
                text=B.strip("\n".join(d.get(k) or "" for k in ("ExternalDescriptionStr", "ExternalResponsibilitiesStr", "ExternalQualificationsStr", "CorporateDescriptionStr"))))
        else: return x, None, "unsupported host"
        return x, base, "ok"
    except Exception as e:
        return x, None, f"{type(e).__name__} {getattr(e, 'code', '')}".strip()
_ashby = {}
def ashby_board(t):
    if t not in _ashby: _ashby[t] = B.ashby(t)
    return _ashby[t]
US = re.compile(r", [A-Z]{2}$|^(NYC|SF|Remote in USA|United States|Remote)$|USA")
def simplify():
    L = json.loads(req(SJ, timeout=90))
    S = [x for x in L if x.get("category") in ("Software", "AI/ML/Data", "Software Engineering") and keep(x["title"]) and any(US.search(l) for l in x["locations"]) and x["date_posted"] > 1719792000]
    S = [x for x in S if not re.search(r"RTX|Northrop|Boeing|General Dynamics|L3Harris|Shield AI|TikTok|ByteDance|Amentum|Peraton|Sierra Nevada|Huntington Ingalls|Applied Physics|CACI|Leidos|ManTech|AMERICAN SYSTEMS|Lockheed|BAE|Booz|MITRE|Aerospace Corp|SpaceX", x["company_name"])]
    S.sort(key=lambda x: -x["date_posted"]); print("candidates", len(S), flush=True)
    res = []
    with cf.ThreadPoolExecutor(12) as ex:
        for n, f in enumerate(cf.as_completed([ex.submit(fetch_one, x) for x in S]), 1):
            res.append(f.result())
            if n % 200 == 0:
                print(n, "done", flush=True); (RAW / "ng_simplify.json").write_text(json.dumps([dict(r, status="Open" if r["sj_active"] else "Closed") for _, r, s in res if r], ensure_ascii=False))
    log = collections.Counter(s for _, _, s in res); print(log.most_common(12))
    (RAW / "ng_simplify_log.json").write_text(json.dumps([dict(company=x["company_name"], title=x["title"], url=x["url"], active=x["active"], result=s) for x, _, s in res], ensure_ascii=False))
    rows = [dict(r, status="Open" if r["sj_active"] else "Closed") for _, r, s in res if r]
    save("simplify", rows)

if __name__ == "__main__": globals()[sys.argv[1]]()
