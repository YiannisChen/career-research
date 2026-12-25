"""Join rule-extracted fields (data/raw/jobs_full.json) with hand-written notes (tools/annotations.tsv) and the batch 1 archive; assign IDs; write public tables without JD text."""
import collections, csv, json, re
from pathlib import Path
T = Path(__file__).resolve().parent; D = T.parent / "data"; RAW = D / "raw"; TODAY = "2026-12-22"
CODE = {"Amazon": "AMZN", "Hewlett Packard Enterprise": "HPE", "Palo Alto Networks": "PANW", "Hudson River Trading": "HRT", "Pure Storage": "PSTG", "Expedia Group": "EXPE", "Two Sigma": "TWOS", "Together AI": "TOGE", "Scale AI": "SCAL", "Snorkel AI": "SNOR", "Epic Games": "EPIC", "C3 AI": "C3AI", "Databricks": "DBX", "ServiceNow": "NOW", "Adobe": "ADBE", "Google": "GOOG", "Microsoft": "MSFT", "Meta": "META", "Apple": "AAPL", "NVIDIA": "NVDA", "Salesforce": "CRM", "Snowflake": "SNOW", "Coinbase": "COIN", "Coherent": "COHR", "Cohere": "COHE", "Cohesity": "COHS", "Figure": "FIGR", "Figma": "FIGM"}
def code(c): return CODE.get(c) or re.sub("[^A-Z0-9]", "", c.upper())[:5]
THEME = {"A": "AI 应用与 Agent", "B": "产品全栈与后端", "C": "云、分布式与平台可靠性", "D": "数据库、存储与数据基础设施", "E": "评测与基准", "F": "前端与移动", "G": "通用池，未指定", "I": "AI 基础设施、推理与编译", "K": "金融、支付与风控", "M": "模型训练与研究", "P": "内部工具与开发者效率", "R": "推荐、搜索与广告", "S": "安全与隐私", "V": "机器人、自动驾驶与嵌入式"}
HIRE = {"G": "集中招聘后匹配团队", "T": "具体团队或产品", "S": "按技术方向招聘"}
B1MAP = {"General language": None, "DSA": "Data structures & algorithms", "OOP": None, "Communication": "Communication", "JavaScript / TypeScript": "JavaScript / TypeScript", "API": "APIs / services", "SQL / Database": "Databases / storage", "Cloud": "Cloud (AWS / GCP / Azure)", "AI tools": "AI coding tools", "LLM / Agents": "LLM / GenAI", "Distributed systems": "Distributed systems", "Testing": "Testing / code quality", "Ops / Observability": "Observability / reliability", "ML fundamentals": "ML fundamentals", "Evaluation": "Model evaluation", "PyTorch / TensorFlow": "PyTorch / TensorFlow / JAX"}
B1 = {r["job_id"]: r for r in csv.DictReader(open(T / "batch1.tsv"), delimiter="\t")}
def b1rows(seen):
    for k, r in B1.items():
        if k in seen: continue
        lvl = {"Early Career": "Experienced"}.get(r["level"], r["level"]); aud = r["audience"]
        yield dict(job_id=k, company=r["company"], level=lvl, title=r["title"], ext_id=r["ext_id"], loc=r["loc"], posted=r["posted"], posted_src="batch 1", cycle=r["cycle"], hiring=HIRE[r["hiring"]], team=r["team"], theme=THEME[r["theme"]], duty=r["duty"], role=r["role"], audience=aud, grad=r["grad"], sponsorship=r["sponsorship"], pay=r["pay"], skills=[x for x in (B1MAP.get(s.strip(), s.strip()) for s in r["skills"].split(";")) if x], skills_req=None, skills_pref=None, status=r["status"], src="batch 1 (official or mirror)", url=r["url"])
def manual():
    """tools/manual.tsv: postings a person-style reading found on pages that must not be collected by script."""
    L = lambda s: [x.strip() for x in s.split(";") if x.strip()]
    for r in csv.DictReader(open(T / "manual.tsv"), delimiter="\t"):
        yield dict(r, posted_src="page", hiring=HIRE[r["hiring"]], theme=THEME[r["theme"]], skills=L(r["skills"]), skills_req=L(r["skills_req"]), skills_pref=L(r["skills_pref"]))
def keep_added(path, ids):
    """Stop instead of dropping rows that were added by hand (tools/add_job.py) since the last snapshot."""
    if path.exists():
        with open(path, newline="", encoding="utf-8") as f:
            lost = [r["job_id"] for r in csv.DictReader(f) if r["job_id"] not in ids and r["accessed"] > TODAY]
        if lost:
            raise SystemExit(f"{path.name}: rerunning would drop {', '.join(lost)}; merge them first")


def main():
    J = json.loads((RAW / "jobs_full.json").read_text()); A = {(a["company"], a["ext_id"], a["title"]): a for a in csv.DictReader(open(T / "annotations.tsv"), delimiter="\t")}
    out, seen, miss, n = [], set(), [], collections.Counter()
    ext1 = {re.search(r"\d{6,}|JBR\d+|R\d+", r["ext_id"])[0]: k for k, r in B1.items() if re.search(r"\d{6,}|JBR\d+|R\d+", r["ext_id"])}
    for c in B1: p = c.rsplit("-", 1); n[p[0][4:]] = max(n[p[0][4:]], int(p[1]))
    for r in J:
        a = A.get((r["company"], r["ext_id"], r["title"]))
        if r["level"] == "Intern":
            if not a: miss.append((r["company"], r["title"])); continue
            if a["merge_into"]: continue
        hit = next((k for e, k in ext1.items() if e in r["ext_id"] or e in r["url"]), None)
        cd = code(r["company"])
        if hit and hit not in seen: jid = hit; seen.add(hit)
        elif r["level"] == "Experienced": jid = f"EXP-{cd}-{n['x' + cd] + 1:03d}"; n["x" + cd] += 1
        else: n[cd] += 1; jid = f"JOB-{cd}-{n[cd]:03d}"
        o = {k: r[k] for k in ("company", "level", "title", "ext_id", "loc", "posted", "posted_src", "cycle", "role", "audience", "grad", "sponsorship", "pay", "skills", "skills_req", "skills_pref", "status", "src", "url")}; o["skills_resp"] = r.get("skills_resp"); o["skills_company"] = r.get("skills_company")
        if r["company"] == "Glean": o["audience"] = "BS/MS/PhD"
        if r["company"] == "Ramp" and "week" in o["pay"] or o["pay"].endswith("- $45."): o["pay"] = "Unknown"
        o["pay"] = o["pay"].rstrip(".,")
        out.append(dict(job_id=jid, **o, hiring=HIRE[a["hiring"]] if a else "未标注", team=a["team"] if a else (r["team"] or "Unknown"), theme=THEME[a["theme"]] if a else "未标注", duty=a["duty"] if a else "未标注"))
    out += list(b1rows(seen)) + list(manual()); assert len({o["job_id"] for o in out}) == len(out), "duplicate ids"; print("not annotated:", miss)
    out.sort(key=lambda o: ({"Intern": 0, "New Grad": 1, "Experienced": 2}[o["level"]], o["company"].lower(), o["job_id"]))
    (RAW / "final.json").write_text(json.dumps(out, ensure_ascii=False))
    for o in out:
        a, c = o.get("audience") or "Unknown", o.get("cycle") or "Unknown"
        o["degree_group"] = "Unknown" if a == "Unknown" else "在读未限定" if a.startswith("在读") else "仅本科" if a == "BS" else "仅 PhD" if a == "PhD" else "明确接受硕士" if "MS" in a else a
        o["season"] = c.split()[0] if " " in c else "未写季节"
        o["id_type"] = "第三方平台 ID" if "mirror" in o["src"] and "official or" not in o["src"] or "linkedin.com" in o["url"] else "企业或官方招聘系统 ID"
    H = ["job_id", "company", "level", "title", "ext_id", "loc", "posted", "posted_src", "cycle", "hiring", "team", "theme", "duty", "role", "audience", "grad", "sponsorship", "pay", "skills_req", "skills_pref", "skills", "status", "src", "url", "accessed", "degree_group", "season", "id_type", "skills_resp", "skills_company"]
    for lvl, f in (("Intern", "jobs-intern.csv"), ("New Grad", "jobs-new-grad.csv"), ("Experienced", "jobs-experienced-sample.csv")):
        keep_added(D / f, {o["job_id"] for o in out})
        with open(D / f, "w", newline="") as h:
            w = csv.writer(h); w.writerow(H); L = [o for o in out if o["level"] == lvl]
            for o in L: w.writerow(["; ".join(o[k]) or "Unknown" if isinstance(o.get(k), list) else (TODAY if k == "accessed" else (o.get(k) or "Unknown")) for k in H])
        print(f, len(L), "companies", len({o["company"] for o in L}))
if __name__ == "__main__": main()
