"""Fetch individual posting pages found through the SimplifyJobs index (discovery only; text comes from the employer page or its Wayback copy).

usage: collect_pages.py direct|workday|wayback <simplify listings.json>
Stops using a host after repeated 403/429 instead of working around it.
"""
import concurrent.futures as cf, collections, datetime, gzip, html, json, re, sys, threading, time, urllib.request, urllib.error, urllib.parse
from pathlib import Path
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
UA = "Mozilla/5.0 (compatible; job-research-client)"
REL = re.compile(r"software|machine learning|\bML\b|\bAI\b|\bAI/ML\b|SWE|SDE|back.?end|full.?stack|front.?end|infrastructure|data engineer|platform|developer|deep learning|distributed|compiler|applied scien|LLM|artificial", re.I)
BAD = re.compile(r"product manag|marketing|\bPM\b|sales|hardware engineer|mechanical|electrical|analyst|forward deployed|solutions? (engineer|architect)|\bASIC\b|silicon|firmware|recruit|designer|technician", re.I)
CO = {c.strip() for c in """Google,Amazon,Microsoft,Meta,Apple,NVIDIA,Netflix,Adobe,Salesforce,Snowflake,Oracle,Intuit,Workday,Atlassian,Uber,Lyft,Airbnb,PayPal,Visa,Mastercard,Capital One,Coinbase,Robinhood,Affirm,Brex,Ramp,Cloudflare,Datadog,MongoDB,Figma,Notion,Vercel,Roblox,TikTok,ByteDance,Snap,LinkedIn,Cohere,Glean,Harvey,Sierra,Replit,Together AI,Lambda,Crusoe,Cerebras,Cohesity,Nutanix,Rippling,Gusto,Dropbox,Cisco,CrowdStrike,Palo Alto Networks,Two Sigma,Autodesk,AMD,Intel,Hewlett Packard Enterprise,Expedia Group,Superhuman,Abridge,Tempus,UiPath,Sentry,WhatNot,Shopify,Samsara,Scale AI,ServiceNow,Clay,Walmart,Dell Technologies,Qualcomm,Databricks,SambaNova Systems,Mistral AI""".split(",")}
NONUS = re.compile(r"canada|\bUK\b|india|germany|france|poland|ireland|singapore|china|japan|taiwan|israel|, ON\b|, BC\b|, QC\b|mexico|brazil|australia|netherlands|switzerland|spain|armenia|serbia|romania|korea|sweden|hong kong", re.I)

def us(x): return any(not NONUS.search(l) for l in x["locations"])
def norm(u): return re.sub(r"[?#].*", "", re.sub(r"/application/?$", "", re.sub(r"[?#].*", "", u))).rstrip("/")
def strip(s):
    s = re.sub(r"<(script|style|svg|noscript)\b.*?</\1>", " ", s, flags=re.S | re.I); s = html.unescape(html.unescape(s))
    s = re.sub(r"<(br|/p|/li|/h\d|/div)[^>]*>", "\n", s); s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t\xa0]+", " ", s)).strip()
class Gate:
    def __init__(s, n, gap): s.sem, s.gap, s.bad, s.lock, s.last = threading.Semaphore(n), gap, 0, threading.Lock(), 0
G = collections.defaultdict(lambda: Gate(3, .3))
WD = Gate(1, 5)  # one Workday request every 5 s across all tenants
G["web.archive.org"] = Gate(2, 1.0)
def fetch(url, accept="text/html"):
    host = url.split("/")[2]; g = G[host]
    if "myworkdayjobs" in host:
        with WD.lock:
            w = WD.last + WD.gap - time.time(); time.sleep(max(0, w)); WD.last = time.time()
    with g.sem:
        if g.bad >= 2: raise RuntimeError("host paused after repeated refusals")
        with g.lock:
            w = g.last + g.gap - time.time(); g.last = max(time.time(), g.last + g.gap)
        if w > 0: time.sleep(w)
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept}), timeout=25); b = r.read(); s = (gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b).decode("utf-8", "ignore"); g.bad = 0; return s
        except urllib.error.HTTPError as e:
            if e.code in (403, 429): g.bad += 1; time.sleep(4)
            raise
def ld(s):
    for b in re.findall(r"<script[^>]*ld\+json[^>]*>(.*?)</script>", s, re.S):
        try: j = json.loads(b, strict=False)
        except Exception: continue
        for x in (j if isinstance(j, list) else [j]):
            if isinstance(x, dict) and x.get("@type") == "JobPosting": return x
def parse(url, s):
    j = ld(s)
    if j: return j.get("title"), (j.get("datePosted") or "")[:10], strip("\n".join(str(j.get(k) or "") for k in ("description", "responsibilities", "qualifications")))
    t = strip(s); h = re.search(r"<title[^>]*>(.*?)</title>", s, re.S); return (html.unescape(h.group(1)).strip() if h else ""), "", t
def one(x, mode):
    u = norm(x["url"]); rec = dict(company=x["company_name"].strip(), title=x["title"], loc="; ".join(x["locations"]), posted=str(datetime.date.fromtimestamp(x["date_posted"])), posted_src="Simplify index", terms=x["terms"], url=u, simplify_active=x["active"], simplify_sponsorship=x["sponsorship"], degrees=x["degrees"], id=x["id"], ats=u.split("/")[2], team="")
    try:
        if mode == "wayback":
            for v in (u, x["url"]):
                c = json.loads(fetch("https://web.archive.org/cdx/search/cdx?filter=statuscode:200&output=json&limit=-2&url=" + urllib.parse.quote(v, safe=""), "application/json") or "[]")
                if len(c) > 1: break
            else: return {**rec, "status": "no archive"}
            ts, o = c[-1][1], c[-1][2]; s = fetch(f"https://web.archive.org/web/{ts}id_/{o}"); rec["archive"] = f"https://web.archive.org/web/{ts}/{o}"
        elif mode == "workday":
            m = re.match(r"https://([^/]+)/(?:[a-z]{2}-[A-Z]{2}/)?([^/]+)/(job/.*)", u); j = json.loads(fetch(f"https://{m[1]}/wday/cxs/{m[1].split('.')[0]}/{m[2]}/{m[3]}", "application/json"))["jobPostingInfo"]
            return {**rec, "status": "ok", "off_title": j["title"], "id": j["jobReqId"], "posted": j.get("startDate") or rec["posted"], "posted_src": "official", "text": strip(j["jobDescription"])}
        elif "oraclecloud" in u:
            m = re.search(r"(https://[^/]+)/.*sites/([^/]+)/job/(\d+)", u); j = json.loads(fetch(f"{m[1]}/hcmRestApi/resources/latest/recruitingCEJobRequisitionDetails?expand=all&onlyData=true&finder=ById;Id=%22{m[3]}%22,siteNumber={m[2]}", "application/json"))["items"]
            if not j: return {**rec, "status": "closed page"}
            j = j[0]; return {**rec, "status": "ok", "off_title": j["Title"], "id": j["Id"], "posted": j["ExternalPostedStartDate"][:10], "posted_src": "official", "text": strip("\n".join(str(j.get(k) or "") for k in ("ExternalDescriptionStr", "ExternalQualificationsStr", "ExternalResponsibilitiesStr")))}
        else: s = fetch(u)
        t, d, txt = parse(u, s); rec.update(off_title=t, text=txt[:20000], status="ok" if len(txt) > 700 else "thin page")
        if d: rec.update(posted=d, posted_src="page")
        return rec
    except Exception as e: return {**rec, "status": f"{type(e).__name__} {getattr(e, 'code', '')} {e if isinstance(e, RuntimeError) else ''}".strip()}

if __name__ == "__main__":
    mode, src = sys.argv[1:3]; past = mode == "wayback_past"; mode = "wayback" if past else mode; d = json.load(open(src)); seen, C = set(), collections.defaultdict(list)
    boards = ("greenhouse", "ashbyhq", "lever.co")
    for x in sorted(d, key=lambda x: (-x["active"], -x["date_posted"])):
        c = x["company_name"].strip(); u = norm(x["url"])
        if c not in CO or not us(x) or not REL.search(x["title"]) or BAD.search(x["title"]) or u in seen: continue
        if x["date_posted"] < 1735689600: continue
        wd, bd = "myworkdayjobs" in u, any(b in u for b in boards)
        if mode == "workday" and not wd or mode == "direct" and (wd or bd or "tesla.com" in u): continue
        if mode == "wayback" and (x["active"] or not (bd or any(k in u for k in ("google.com", "amazon.jobs", "smartrecruiters", "careers.withwaymo")))): continue
        if past and not ("Summer 2026" in str(x["terms"]) or x["date_posted"] < 1767225600): continue
        seen.add(u); C[c].append(x)
    cap = {"direct": 14, "workday": 9, "wayback": 6}[mode]; todo = [x for L in C.values() for x in L[:cap]]
    print(mode, "companies", len(C), "todo", len(todo), flush=True); t0 = time.time(); out = []
    with cf.ThreadPoolExecutor(20 if mode == "direct" else 3) as ex:
        for r in ex.map(lambda x: one(x, mode), todo): out.append(r)
    (RAW / f"pages_{mode}{'_past' if past else ''}.json").write_text(json.dumps(out, ensure_ascii=False)); print(round(time.time() - t0), "s")
    by = collections.defaultdict(collections.Counter)
    for r in out: by[r["company"]][r["status"]] += 1
    for c, k in sorted(by.items()): print(c, dict(k))
