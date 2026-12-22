"""把研究数据整理成一个 xlsx，供导入 Google Sheets。用法：python3 tools/build_sheet_import.py <输出路径>"""
import csv, json, re, sys, pathlib, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
GH = "https://github.com/YiannisChen/career-research/blob/claude/phase-1b-market-research/"
TODAY = "2026-12-22"
load = lambda n: list(csv.DictReader(open(f"data/{n}.csv")))
I, N, X = load("jobs-intern"), load("jobs-new-grad"), load("jobs-experienced-sample")
IDS = "Google,Amazon,Microsoft,Meta,Apple,Databricks,ServiceNow,Adobe,Salesforce,Snowflake,NVIDIA,Anthropic,OpenAI,Scale AI,Glean,Netflix,LinkedIn,TikTok,ByteDance,MongoDB,Datadog,Cloudflare,Rubrik,Palantir,Palo Alto Networks,Stripe,Ramp,Coinbase,Robinhood,DoorDash,Uber,Pinterest,Roblox,Snap,Figma,Notion,Sierra,Harvey,Together AI,Replit,Waymo,Zoox,Anduril,Verkada,Neuralink".split(",")
IDS += sorted({r["company"] for r in I + N} - set(IDS), key=str.lower)
IDS += sorted({r["company"] for r in X} - set(IDS), key=str.lower)
IDS = [c for c in IDS if c != "Cisco"] + ["Cisco"]  # 后来加入的公司排在末尾，避免编号变动
CO = {c: f"CO-{i:03d}" for i, c in enumerate(IDS, 1)}
SLUG = {"TikTok": "tiktok-bytedance", "ByteDance": "tiktok-bytedance"}
def report(c):
    p = f"companies/{SLUG.get(c, c.lower().replace(' ', '-'))}.md"
    return p if pathlib.Path(p).exists() else None
IND = dict(x.split("=") for x in """Netflix=Streaming, Ads;LinkedIn=Professional network, Ads;TikTok=Short video, Ads, Commerce;ByteDance=Consumer internet, AI, Cloud;MongoDB=Database;Datadog=Observability;Cloudflare=Network, Security, Edge compute;Rubrik=Data security;Palantir=Data and AI platform;Palo Alto Networks=Security;Stripe=Payments;Ramp=Corporate cards, Finance software;Coinbase=Crypto;Robinhood=Retail brokerage;DoorDash=Delivery marketplace;Uber=Mobility, Delivery;Pinterest=Social, Ads;Roblox=Games platform;Snap=Social, Ads, AR;Figma=Design software;Notion=Productivity software;Sierra=Customer service agents;Harvey=Legal AI;Together AI=AI cloud, Inference;Replit=AI coding platform;Waymo=Autonomous driving;Zoox=Autonomous driving;Anduril=Defense technology;Verkada=Physical security, IoT;Neuralink=Brain-computer interface;Abridge=Healthcare AI;Affirm=Consumer lending;Appian=Low-code platform;Benchling=Life science software;Block=Payments;C3 AI=Enterprise AI;Clay=Go-to-market software;Cohere=AI models;Cohesity=Data security;Crusoe=AI infrastructure;Duolingo=Education;Epic Games=Games, Engine;Expedia Group=Travel;Figure=Unknown;Gusto=Payroll;Hewlett Packard Enterprise=Servers, Networking;Hudson River Trading=Trading;Instacart=Grocery delivery;Intuit=Financial software;Lyft=Mobility;Modal=AI cloud;PayPal=Payments;Pure Storage=Storage;Qualcomm=Semiconductors;Rippling=HR and IT software;Sentry=Developer tools;Snorkel AI=AI data;Superhuman=Productivity software;Two Sigma=Trading;UiPath=Automation;Veeva=Life science software;Cisco=Networking, Security;Vercel=Developer cloud""".split(";"))
SUB = {"LinkedIn": "Subsidiary of Microsoft", "Waymo": "Subsidiary of Alphabet", "Zoox": "Subsidiary of Amazon"}
sec = pathlib.Path("sources/sec-financials.md").read_text().upper()
SECN = {"Block": "BLOCK, INC", "Instacart": "MAPLEBEAR", "Snap": "SNAP INC", "Uber": "UBER TECH", "Figma": "FIGMA", "Pure Storage": "EVERPURE"}
def pub(c):
    if c in SUB: return SUB[c]
    return "Public" if re.search(r"\| *[A-Z.]+ \| *" + re.escape(SECN.get(c, c.upper())), sec) else "Unknown"
core = lambda r: r["level"] == "Intern" and r["audience"] != "PhD" and not r["role"].startswith(("Research", "Data Science"))
wb = Workbook(); wb.remove(wb.active)
def sheet(name, head, rows, widths=None):
    ws = wb.create_sheet(name); ws.append(head)
    for r in rows: ws.append(["" if v is None else v for v in r])
    for c in ws[1]: c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="E8EDF3"); c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, w in enumerate(widths or [], 1): ws.column_dimensions[ws.cell(1, i).column_letter].width = w
    ws.freeze_panes = "A2"; print(name, len(rows)); return ws
have = {f"JOB-DBX-00{i}" for i in range(1, 6)} | {f"JOB-NOW-00{i}" for i in range(1, 9)} | {f"JOB-ADBE-00{i}" for i in range(1, 10)}
ext = lambda r: [r["cycle"], r["hiring"], r["team"], r["theme"], r["duty"], r["skills_req"], r["skills_pref"], r["audience"], r["posted_src"], r["src"], "Y" if core(r) else "N", "Phase 1B"]
def job(r): return [r["job_id"], CO[r["company"]], r["title"], r["role"], r["level"], r["loc"], r["posted"], r["status"], r["skills"], r["url"], r["accessed"], "", r["ext_id"], r["audience"], r["grad"], r["pay"], r["sponsorship"]] + ext(r)
J = I + N
sheet("imp_jobs", [f"c{i}" for i in range(29)], [job(r) for r in J if r["job_id"] not in have])
by = {r["job_id"]: r for r in J}; print("batch-1 matched", sorted(have & set(by)), "missing", sorted(have - set(by)))
order = [f"JOB-DBX-00{i}" for i in range(1, 6)] + [f"JOB-NOW-00{i}" for i in range(1, 9)] + [f"JOB-ADBE-00{i}" for i in range(1, 10)]
XB = {r["ext_id"]: r for r in X}
sheet("imp_jobs_old", ["Cycle", "Hiring Type", "Team / Product", "Theme", "Responsibilities (summary)", "Required Skills", "Preferred Skills", "Audience", "Posted Date Source", "Source Type", "Core Sample", "Phase"], [ext(by[i])[:-1] + ["Batch 1, annotated in Phase 1B"] if i in by else ["Unknown"] * 10 + ["N", "Batch 1"] for i in order])
cnt = lambda L: collections.Counter(r["company"] for r in L); ci, cn, cx = cnt(I), cnt(N), cnt(X)
def corow(c):
    p = report(c); return [GH + p if p else "", "Report complete" if p else "Job sample only", ci[c], cn[c], cx[c]]
sheet("imp_co_new", [f"c{i}" for i in range(16)], [[CO[c], c, IND.get(c, "Unknown"), pub(c), "Unknown", "Not assigned", GH + report(c) if report(c) else "", next((r["url"] for r in J + X if r["company"] == c), ""), TODAY, "", "Phase 1B complete" if report(c) else "Job sample only"] + corow(c) for c in IDS[15:]])
sheet("imp_co_old", ["Phase 1B Report", "Phase 1B Status", "Intern JDs", "New Grad JDs", "Experienced Sample"], [corow(c) for c in IDS[:15]])
P, k = [], 10
for c in IDS:
    p = report(c)
    if not p or c in ("Databricks", "ServiceNow", "Adobe", "ByteDance"): continue
    m = re.search(r"\n\|([^\n]*)\|\n\|[-| ]+\|\n((?:\|.*\n)+)", pathlib.Path(p).read_text()); h = [x.strip() for x in m[1].split("|")]
    for line in m[2].splitlines():
        v = [x.strip() for x in line.strip("|").split("|")]; u = re.search(r"\((https?://[^)]+)\)", line)
        cl = lambda s: re.sub(r"\s+", " ", re.sub(r"\[\[?[^\]]*\]\([^)]*\)\]?|\[JD[^\]]*\]|\[(事实|第三方|推断|公司口径)[^\]]*\]", "", s)).strip(" 、，")
        cat, name = (v[0], v[1]) if h[1] in ("代表产品", "产品") else ("", v[0]); rest = v[2:] if cat else v[1:]; rh = h[2:] if cat else h[1:]
        P.append([f"PRD-{k:03d}", CO[c], cl(name), cat, "；".join(f"{a}：{cl(b)}" for a, b in zip(rh, rest) if cl(b)), u[1] if u else "", TODAY, "" if u else "来源见报告；描述未逐条核对", GH + p]); k += 1
sheet("imp_products", [f"c{i}" for i in range(9)], P)
G = collections.defaultdict(list); [G[(r["company"], r["team"], r["theme"], r["hiring"])].append(r) for r in I]
sheet("P1B Product-Team Map", ["Company ID", "Company", "Team / Product", "Theme", "Hiring Type", "Intern JDs", "Engineering Work (from JD)", "Audience", "Job IDs", "Report"],
  [[CO[c], c, t, th, hi, len(L), "；".join(dict.fromkeys(r["duty"] for r in L)), "；".join(dict.fromkeys(r["audience"] for r in L)), "; ".join(r["job_id"] for r in L), GH + report(c) if report(c) else ""] for (c, t, th, hi), L in sorted(G.items(), key=lambda x: (CO[x[0][0]], x[0][1]))], [11, 20, 34, 22, 22, 10, 60, 14, 34, 40])
d = json.load(open("data/stats.json")); m = lambda key: {a: (b, c / 100) for a, b, c in d[key]}
A, SW, AI, NG, EX = (m(x) for x in ("skills_core", "skills_core_swe", "skills_core_ai", "skills_new_grad", "skills_experienced")); byc = dict(map(tuple, d["skills_core_by_company"])); rq = {a: c / 100 for a, b, c, q in d["reqsection_core"]["any"]}
ws = sheet("P1B Skill Demand", ["Skill", f"Core Intern JDs (n={d['core']})", "Share of Core", f"Companies (n={d['core_companies']})", f"In Requirement Sections (n={d['reqsection_core']['n']})", f"SWE Family (n={d['n_core_swe']})", f"AI/MLE Family (n={d['core']-d['n_core_swe']})", f"New Grad (n={d['new_grad']})", f"Experienced Sample (n={d['experienced']})", "Source"],
  [[s, n, c / 100, byc.get(s, 0), rq.get(s, 0)] + [t.get(s, (0, 0))[1] for t in (SW, AI, NG, EX)] + ["tools/stats.py, 2026-12-22"] for s, n, c in d["skills_core"]], [30, 14, 12, 14, 18, 14, 14, 12, 16, 28])
for row in ws.iter_rows(min_row=2):
    for i in (2, 4, 5, 6, 7, 8): row[i].number_format = "0%"
t = pathlib.Path("sources/phase-1b-source-coverage.md").read_text().split("\n## "); rows = []
for sec_ in t[1:]:
    title = re.sub(r"^\d+\. ", "", sec_.split("\n")[0])
    if title.startswith("主要偏差"): rows += [[title, x[1], x[2], ""] for x in re.finditer(r"\d+\. \*\*(.+?)\*\*(.*)", sec_)]; continue
    for line in [l for l in sec_.splitlines() if l.startswith("|")][2:]:
        v = [x.strip().replace("**", "") for x in line.strip("|").split("|")]; link = re.findall(r"\((https?://[^)]+)\)", line)
        rows.append([title] + [re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", x) for x in v[:2]] + ["\n".join(link) if link else (v[2] if len(v) > 2 else "")])
sheet("P1B Source Coverage", ["Section", "Item", "Status or Count", "Notes or Link"], rows, [26, 40, 50, 70])
sheet("P1B Experienced Sample", ["Job ID", "Company ID", "Company", "Title", "Team", "Role Type", "Location", "Posted Date", "Status", "Required Skills", "Key Skills", "Compensation", "Sponsorship", "Source URL", "Last Verified"], [[r["job_id"], CO[r["company"]], r["company"], r["title"], r["team"], r["role"], r["loc"], r["posted"], r["status"], r["skills_req"], r["skills"], r["pay"], r["sponsorship"], r["url"], r["accessed"]] for r in X], [16, 11, 18, 44, 28, 16, 24, 12, 10, 40, 40, 20, 14, 44, 12])
for w in wb:
    for row in w.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith(("=", "+")): print("formula-like", w.title, c.coordinate, c.value[:40])
print("companies", len(IDS), IDS[45:]); wb.save(sys.argv[1])
