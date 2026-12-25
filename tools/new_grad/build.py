"""Turn raw New Grad postings (data/raw/ng_*.json, git-ignored) plus tools/new_grad/browser.tsv into data/jobs-new-grad.csv.

Existing rows of jobs-new-grad.csv keep their job_id; hand labels live in tools/new_grad/labels.tsv (keyed by URL).
Rules extract only what the posting says. Missing values stay Unknown.
"""
import collections, csv, json, re, sys, html
from pathlib import Path
T = Path(__file__).resolve().parent; ROOT = T.parents[1]; D = ROOT / "data"; RAW = D / "raw"
sys.path.insert(0, str(ROOT / "tools")); import build_jobs as J
TODAY = "2026-12-24"
US = re.compile(r"\b(AL|AK|AZ|AR|CA|CO|CT|DE|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY|DC)\b|United States|\bUSA?\b|New York|San Francisco|Seattle|Washington|Boston|Austin|Chicago|Mountain View|Palo Alto|San Mateo|Bellevue|Sunnyvale|Santa Clara|San Jose|NYC|\bSF\b")
NONUS = re.compile(r"London|Dublin|Toronto|Singapore|Warsaw|Aarhus|Bucharest|Barcelona|Doha|Seoul|Vancouver|Taiwan|India\b|Canada|, UK|Belfast|Glasgow|Manchester|Crewe|Basildon|Cambridge, United Kingdom", re.I)
DROP = re.compile(r"extern\b|fellowship|postdoc|quantitative research|algorithm developer|web developer|\bappointee\b|hire-to-train|internship", re.I)
CAP = {  # capability -> evidence phrases in duty/qualification text
 "系统与架构设计": r"system design|architect(ure|ing)? (of|and)?|design(ing)? (and (build|implement)\w* )?(scalable|distributed|reliable|robust)? ?(systems|services|platforms)|design (patterns|decisions)|end.to.end (design|architecture)",
 "调试陌生系统与根因分析": r"debug|troubleshoot|root.caus|diagnos|investigat\w+ (problems|issues|bugs|application)",
 "分布式系统推理": r"distributed (systems?|computing|storage|data|architecture)|consistency|consensus|fault.toleran|concurren|multi.?thread",
 "可靠性与运维": r"reliab|observab|on.?call|operational excellence|production (systems?|issues|environment)|incident|monitoring|high.?availability",
 "性能分析与优化": r"performance|latency|throughput|profil\w+|optimi[sz]",
 "测试与代码质量": r"\btest(s|ing)?\b|code review|code quality|maintainab",
 "评测设计": r"\bevals?\b|evaluat\w+ (framework|pipeline|metric|model|harness|quality|performance of)|benchmark|offline evaluation|a/b test",
 "需求到技术方案": r"(customer|user|stakeholder|business|product) (needs|requirements|problems|workflows|feedback)|translate \w+ requirements|work(ing)? (directly )?with (customers|users)|ambigu",
 "安全与权限": r"secur(e|ity)|privacy|access control|authenticat|authoriz\w+ (model|system)",
 "数据建模与数据系统": r"data model|database|schema|data (pipeline|platform|infrastructure|warehouse)|SQL",
 "Owner 意识与独立交付": r"ownership|own (the|end|features|projects)|end.to.end|autonom|independently|0.to.1|zero to one",
 "使用并校验 AI 编码工具": r"AI.{0,20}(coding|code|assist|tools|agents? (for|to) (develop|build))|copilot|cursor|claude code|agentic (coding|development)",
 "构建 LLM / Agent 功能": r"\bLLMs?\b|large language|agentic|\bagents?\b(?!cy)|\bRAG\b|generative AI|GenAI|prompt",
}
CAP = {k: re.compile(v, re.I) for k, v in CAP.items()}
def years(t):
    """minimum professional experience demanded in the required section"""
    m = [int(a) for a in re.findall(r"(?<![\d-])([1-9])\s*\+?\s*(?:-\s*\d\s*)?years?.{0,40}?(?:professional|industry|relevant|work|software|experience)", t[:6000], re.I)]
    return max(m) if m else 0
def level_check(title, t, req):
    x = title.lower(); y = years(req or t)
    if re.search(r"phd", x) or re.search(r"research (scientist|engineer)|ai researcher|\bresearcher\b", x): return "研究 / PhD 倾向"
    if re.search(r"forward deploy|deployed engineer|ai builder|solutions? engineer|\bapx\b", x): return "面向客户部署岗"
    if re.search(r"radar|\brf\b|mission systems|systems engineer i, ii|^2027 early career systems engineer|hardware|vlsi|applied systems engineering", x): return "非软件工程主线"
    if y >= 2 and not re.search(r"new (grad|college)|university grad|early.career|entry.level", x): return "标题像初级、要求有经验"
    return "真实入门级"
def norm(title): return re.sub(r"[^a-z0-9+]+", " ", re.sub(r"\((texas|university|uiuc|nc state|mines|mizzou)[^)]*\)|\((nyc|sf)\)|\b20(26|27) start dates?\b", "", title.lower())).strip()
def load():
    for f in ("boards", "amazon", "workday", "simplify"):
        p = RAW / f"ng_{f}.json"
        if p.exists(): yield from json.loads(p.read_text())
def collect():
    groups = {}
    for r in load():
        title = re.sub(r"\s+", " ", html.unescape(r["title"])).strip(); loc = r["loc"] or "Unknown"
        first_loc_non_us = NONUS.search(loc) and not US.search(loc)
        if first_loc_non_us or not (US.search(loc) or re.search("remote", loc, re.I)): continue
        if DROP.search(title) or len(r["text"]) < 700: continue
        if r.get("source") != "boards" and (r.get("posted") or "9999")[:4] < "2024" and r["company"] != "Palantir": continue
        co = {"Veeva Systems": "Veeva", "Salesforce.com": "Salesforce"}.get(r["company"], r["company"])
        k = (co, norm(title))
        if k in groups:
            g = groups[k]
            if loc not in g["loc"] and len(g["loc"]) < 200: g["loc"] += "; " + loc
            if r["status"] == "Open": g["status"] = "Open"
            g["merged"] += 1; continue
        groups[k] = dict(r, company=co, title=title, loc=loc, merged=0)
    return list(groups.values())
H = ["job_id", "company", "level", "title", "ext_id", "loc", "posted", "posted_src", "cycle", "hiring", "team", "theme", "duty", "role", "audience", "grad", "sponsorship", "pay", "skills_req", "skills_pref", "skills", "status", "src", "url", "accessed", "degree_group", "season", "id_type", "skills_resp", "skills_company",
     "level_check", "min_years", "capabilities", "employer_group", "product", "interview_evidence"]

DOMAIN = {"P": "产品全栈与后端", "I": "云、分布式与平台基础设施", "D": "数据库、存储与数据系统", "A": "AI 应用与 Agent", "M": "模型训练与研究", "G": "GPU、推理与编译", "S": "安全与隐私", "R": "机器人、嵌入式与仿真", "F": "金融与交易系统", "E": "企业内部与行业业务系统", "C": "客户侧部署", "X": "非软件工程主线"}
GROUPS = {"Big Tech": "Amazon Google Microsoft Meta Apple NVIDIA Twitch", "Enterprise Software": "ServiceNow Salesforce Adobe Palantir", "Data & Infra": "Databricks Snowflake MongoDB Datadog Cloudflare SingleStore Qumulo InterSystems Mirantis", "AI 应用": "Glean Sierra Harvey Replit Perplexity Scale~AI Notion"}
def group(c, d):
    for g, s in GROUPS.items():
        if c.replace(" ", "~") in s.split(): return g
    return "金融" if d == "F" else "AI 应用" if d == "A" else "其他雇主"
def cyc(title, text, posted):
    m = re.search(r"\b(20(?:2[4-8]))\b", title) or re.search(r"(?:start(?:ing)?|class of|graduat\w+)[^.\n]{0,40}?\b(20(?:2[4-8]))\b", text, re.I)
    return (m[1], "标题或正文") if m else ((str(int(posted[:4]) + (posted[5:7] >= "07")), "按发布日期推断") if posted[:4].isdigit() and posted[:4] >= "2024" else ("Unknown", ""))
EVID = {"Amazon": "有候选人自述与 Glassdoor 记录，见 research/interviews/new-grad-candidate-intelligence.md", "Stripe": "LeetCode 单例", "Databricks": "LeetCode 单例 (2024)", "Salesforce": "LeetCode 2 例 (地点含印度或未知)"}
def keep_added(path, ids):
    """Stop instead of dropping rows that were added by hand (tools/add_job.py) since the last snapshot."""
    if path.exists():
        with open(path, newline="", encoding="utf-8") as f:
            lost = [r["job_id"] for r in csv.DictReader(f) if r["job_id"] not in ids and r["accessed"] > TODAY]
        if lost:
            raise SystemExit(f"{path.name}: rerunning would drop {', '.join(lost)}; merge them first")


def main():
    lab = {r["url"]: r for r in csv.DictReader(open(T / "labels.tsv"), delimiter="\t")}
    old = list(csv.DictReader(open(D / "jobs-new-grad.csv")))
    prev = [r for r in old if not re.match(r"JOB-NG-\d", r["job_id"])]   # JOB-NG-H* rows come from tools/history/merge_ng.py   # rows that existed before this phase
    key = lambda u: u.split("?")[0].rstrip("/") if "gh_jid" not in u else u
    have = {key(r["url"]): r for r in prev}; have_t = {(r["company"], norm(r["title"])): r for r in prev}
    out = {r["job_id"]: dict(r) for r in prev}; n = 0
    def put(company, title, url, rec):
        nonlocal n
        r = have.get(key(url)) or have_t.get((company, norm(title)))
        if r:
            for k in ("level_check", "min_years", "capabilities", "product"): out[r["job_id"]][k] = rec[k]
        else:
            n += 1; jid = f"JOB-NG-{n:03d}"; out[jid] = dict(rec, job_id=jid)
    for j in collect():
        l = lab.get(j["url"])
        if not l: continue
        text = J.clean(j["text"]); body, other = J.job_text(text); pref = J.sect(text, J.PREF, r"\n\s*(compensation|benefits|about (us|the)|pay range|what we offer|equal|salary|our values)"); req = J.sect(text, J.REQ, J.STOP)
        A, _ = J.aud(j["title"], text); g, _ = J.grad(text); s, q = J.spon(text); s = "不提供" if re.search(r"no sponsorship (is )?(offered|available)", q, re.I) else s; posted = (j.get("posted") or "Unknown")[:10]; c, how = cyc(j["title"], text, posted)
        L = lambda t: [k for k, p in J.SK.items() if p.search(t)]
        d = l["domain"]; lc = level_check(j["title"], text, req)
        if d == "X": lc = "非软件工程主线"
        if d == "C" and lc == "真实入门级": lc = "面向客户部署岗"
        if d == "M" and re.search("research|PhD", j["title"], re.I): lc = "研究 / PhD 倾向"
        put(j["company"], j["title"], j["url"], dict(company=j["company"], level="New Grad", title=j["title"], ext_id=j.get("id"), loc=j["loc"], posted=posted, posted_src=j.get("posted_src") or "official", cycle=c, hiring="未标注", team=j.get("team") or "Unknown", theme=DOMAIN[d], duty=l["product"], role=J.role(j["title"], text), audience=A, grad=g, sponsorship=s, pay=J.pay(text).rstrip(".,"),
            skills_req=L(req), skills_pref=L(pref), skills=L(body), status=j["status"], src=j.get("src"), url=j["url"], accessed=TODAY, skills_resp=[], skills_company=[], level_check=lc, min_years=years(req or text), capabilities=[k for k, p in CAP.items() if p.search(body)], employer_group=group(j["company"], d), product=l["product"]))
    for r in csv.DictReader(open(T / "browser.tsv"), delimiter="\t"):
        put("NVIDIA", r["title"], r["url"], dict(company="NVIDIA", level="New Grad", title=r["title"], ext_id=r["ext_id"], loc=r["loc"], posted=r["posted"], posted_src="official", cycle=(re.search(r"20\d\d", r["title"]) or ["Unknown"])[0], team="Unknown", theme=DOMAIN[r["domain"]], duty=r["product"], role=J.role(r["title"], ""), audience=r["audience"], grad="Unknown", sponsorship="Unknown", skills=r["skills"].split("; "), status="Open", src="official page (browser)", url=r["url"], accessed=TODAY, level_check=r["level_check"], min_years=r["min_years"], capabilities=r["capabilities"].split("; "), employer_group="Big Tech", product=r["product"]))
    for o in out.values():
        a = o.get("audience") or "Unknown"; c = o.get("cycle") or "Unknown"
        o["degree_group"] = o.get("degree_group") or ("Unknown" if a == "Unknown" else "在读未限定" if a.startswith("在读") else "仅本科" if a == "BS" else "仅 PhD" if a == "PhD" else "明确接受硕士" if "MS" in a else a)
        o["season"] = o.get("season") or "未写季节"; o["id_type"] = o.get("id_type") or "企业或官方招聘系统 ID"
        if not o.get("employer_group"): o["employer_group"] = group(o["company"], "A" if "AI 应用" in o.get("theme", "") else "")
        if not o.get("level_check"): o["level_check"] = level_check(o["title"], "", "")
        o["interview_evidence"] = EVID.get(o["company"], "Unknown")
    keep_added(D / "jobs-new-grad.csv", set(out))
    with open(D / "jobs-new-grad.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(H)
        for o in sorted(out.values(), key=lambda o: (o["company"].lower(), o["job_id"])):
            w.writerow([("; ".join(x for x in o[k] if x) or "Unknown") if isinstance(o.get(k), list) else (o.get(k) if o.get(k) not in (None, "") else "Unknown") for k in H])
    V = list(out.values())
    print("rows", len(V), "companies", len({o["company"] for o in V}), "new", n, "preexisting", len(prev))
    for k in ("level_check", "employer_group", "theme", "cycle", "sponsorship", "degree_group", "status"): print(k, collections.Counter(o.get(k) for o in V).most_common(12))
if __name__ == "__main__": main()
