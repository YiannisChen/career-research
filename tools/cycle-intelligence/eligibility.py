"""Would the 2027-cycle postings accept this candidate one cycle later? Six gates per posting, then one verdict.

Candidate: MS in CS, enrolled Fall 2027, F-1, graduating May 2029 (S1) or Dec 2029 (S2). Postings are the 2027 cycle, so dates are shifted:
  interns    summer 2027 -> summer 2028, one year:  S1 = May 2028, S2 = Dec 2028
  new grads  2027 start  -> 2029 start,  two years: S1 = May 2027, S2 = Dec 2027
  S2next = the same Dec 2029 graduate one recruiting year later: summer 2029 interns, 2030-start new grads (graduation gate only)
Verdict: confirmed ineligible = at least one gate fails on explicit text. Confirmed eligible = degree, graduation and work authorization all pass on explicit text.
Everything else is Unknown. A posting that says nothing about work authorization is never "eligible".
Passing means the 2027 rules would have allowed it. It does not say the same rules will apply in 2028-29.

Input: full-text boards in data/raw (git-ignored) when present; postings that are no longer on a board fall back to the fields in data/jobs-*.csv,
where a single graduation date without its sentence is ambiguous and stays Unknown. No posting text is written out.
"""
import json, re, sys
import pandas as pd
from series import OUT, ROOT
sys.path.insert(0, str(ROOT / "tools"))
import build_jobs as b
from us_geo import is_us, us_posting

MON = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
SEASON = {"spring": (3, 6), "summer": (6, 9), "fall": (9, 12), "autumn": (9, 12), "winter": (12, 15)}     # winter runs into March of the next year
CAND = {"Intern": {"S1": 2028 * 12 + 5, "S2": 2028 * 12 + 12, "S2next": 2027 * 12 + 12}, "New Grad": {"S1": 2027 * 12 + 5, "S2": 2027 * 12 + 12, "S2next": 2026 * 12 + 12}}
OPEN = r"or later|or after|and later|and beyond|或之后|不早于|no earlier"
DATE = r"((?:early to mid|early|mid|late)?\s*(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*|spring|summer|fall|autumn|winter)(?:\s*(?:/|or|and)\s*(?:spring|summer|fall|winter|may|june|december))?(?:\s+of)?,?\s*|(?:early to mid|early|mid|late)[\s-]+)?(20(?:2[6-9]|3[01]))"

def span(prefix, year):
    """Month range covered by one date expression, as year*12+month."""
    y = int(year) * 12; w = re.findall(r"[a-z]+", (prefix or "").lower()); r = [SEASON[x] for x in w if x in SEASON] + [(MON[x[:3]],) * 2 for x in w if x[:3] in MON and x not in SEASON and x not in ("mid",)]
    part = [dict(early=(1, 4), mid=(5, 8), late=(9, 12))[x] for x in w if x in ("early", "mid", "late")]
    if not r: r = part                                           # "early to mid 2028"
    return (y + min(a for a, _ in r), y + max(c for _, c in r)) if r else (y + 1, y + 12)

def window(txt, quoted):
    """(low, high) in months, or None when nothing usable. quoted = we have the sentence, so a lone date can be read safely."""
    if not txt or txt == "Unknown": return None
    if "继续就读" in txt or "继续在读" in txt or "至少还有一学期" in txt: return (None, None)       # must return to school: any later graduation passes
    if quoted:
        m = re.search(r"(graduat|conferral|completion date|class of)", txt, re.I); t = txt[max(0, m.start() - 60):] if m else txt
        t = re.split(r"available for|start date|may or june|internships are only|able to start|flexible start", t, flags=re.I)[0]
    else: t = re.split(r" – (?=may or june)", txt, flags=re.I)[0]
    f = [span(a, y) for a, y in re.findall(DATE, t, re.I)]
    if not f: return None
    lo, hi = min(x[0] for x in f), max(x[1] for x in f)
    if quoted and re.search(OPEN, t, re.I) or not quoted and re.search(OPEN, txt): return (f[0][0], None)
    if quoted and re.search(r"before\s+" + DATE, t, re.I): return (None, f[0][0] - 1)
    if quoted and re.search(r"\bby\s+" + DATE + "|or earlier", t, re.I): return (None, hi)
    if not quoted and len(f) == 1: return None
    if not quoted and re.fullmatch(r".*20\d\d – 20\d\d", txt) : return None                       # "December 2027 – 2027": the sentence said "or later" in some postings
    return (lo, hi)

def grad_gate(w, c): return "Unknown" if w is None else "Pass" if (w[0] is None or c >= w[0]) and (w[1] is None or c <= w[1]) else "Fail"

def degree_gate(a): return {"Unknown": "Unknown", "在读，学位未限定": "Pass"}.get(a, "Pass" if "MS" in a else "Fail")

def auth_gate(s, q):
    """Work authorization for an F-1 student. Returns gate, reason."""
    if s == "限美国公民 / 美国人身份 / 许可": return "Fail", "只收公民、US person 或可办 clearance 者"
    if s == "提供 / 可支持": return "Pass", "明确可 sponsor"
    if s.startswith("F-1 CPT 可"): return "Pass", "明确接受 F-1 CPT"
    if s == "不提供": return ("Fail", "明确排除 OPT 或在读签证") if re.search(r"\bOPT\b|\bF-1\b|\bCPT\b", q) else ("Unknown", "不提供 sponsorship；是否接受 CPT/OPT 未写")
    if s == "仅提及出口管制": return "Unknown", "出口管制，按国籍个案判断"
    if s == "提及工作许可" and not re.search(r"E-Verify", q): return "Unknown", "要求有工作许可；未写 CPT/OPT 是否算"
    return "Unknown", "岗位没有写"

def cpt_gate(level, cyc):
    if level != "Intern": return "不适用（用 OPT）"
    if re.search(r"Winter|Spring", cyc): return "Fail"          # winter/spring 2028 falls before one full academic year is completed
    return "Pass（需学校批准）" if re.search(r"Summer|^2027$", cyc) else "Unknown"

def fresh():
    rows, seen = [], set()
    for f in sorted(b.RAW.glob("board_*.json")):
        for j in json.loads(f.read_text()):
            t, x = j["title"], j["text"] or ""; lv = "New Grad" if b.NG.search(t) and not b.INT.search(t) else "Intern" if b.INT.search(t) else None
            if not lv or not b.TECH.search(t) or b.OUT.search(t) or not us_posting(t, j["loc"] or ""): continue
            k = (j["company"], re.sub(r"\W+", " ", t).strip().lower())
            if k in seen: continue
            seen.add(k); s, q = b.spon(x); g, gq = b.grad(x); a, _ = b.aud(t, x)
            if a == "Unknown" and re.search(r"\bBS/MS\b(?!/)", x): a = "BS/MS"            # "BS/MS in Computer Science", without the word enrolled
            rows.append(dict(company=j["company"], level=lv, title=t.strip(), cycle=(lambda c: "Unknown" if c != "Unknown" and c.lower() in g.lower() else c)(b.cycle(t, x, [], j["posted"])), role=b.role(t, x), audience=a, grad=g, window=window(gq if g != "需在实习后继续就读" else g, True), spon=s, quote=q, url=j["url"], us_location="已写明", read="岗位全文 2026-12-23"))
    return rows

def stored(known):
    rows = []
    for lv, f in (("Intern", "jobs-intern"), ("New Grad", "jobs-new-grad")):
        for r in pd.read_csv(ROOT / f"data/{f}.csv").itertuples():
            if (r.company, re.sub(r"\W+", " ", r.title).strip().lower()) in known: continue
            rows.append(dict(company=r.company, level=lv, title=r.title, cycle=str(r.cycle), role=r.role, audience=r.audience, grad=r.grad, window=window(r.grad, False), spon=r.sponsorship, quote="", url=r.url, us_location="已写明" if is_us(str(r.loc)) else "地点未写", read=f"仓库字段 {r.accessed}，状态 {r.status}"))
    return rows

def verdict(r, s):
    g = [r.degree, r["grad_" + s], r.work_auth] + ([r.cpt_timing] if r.level == "Intern" else [])
    if "Fail" in g: return "confirmed ineligible"
    return "confirmed eligible" if g[:3] == ["Pass"] * 3 and (r.level != "Intern" or r.cpt_timing.startswith("Pass")) else "Unknown"

def main():
    F = fresh()
    if not F: print("no raw boards; keeping the committed eligibility.csv"); return
    known = {(r["company"], re.sub(r"\W+", " ", r["title"]).strip().lower()) for r in F}; d = pd.DataFrame(F + stored(known))
    d["in_2027_cycle"] = d.cycle.str.contains("2027") | d.title.str.contains("2027"); d["target_role"] = ~d.role.isin(["Research / Applied Science", "Embedded / Robotics SWE", "Frontend / Mobile SWE", "Security SWE"])
    d["degree"] = d.audience.map(degree_gate); d["cpt_timing"] = [cpt_gate(l, c) for l, c in zip(d.level, d.cycle)]
    a = [auth_gate(s, q) for s, q in zip(d.spon, d.quote)]; d["work_auth"], d["work_auth_note"] = [x[0] for x in a], [x[1] for x in a]
    for s in ("S1", "S2", "S2next"): d["grad_" + s] = [grad_gate(w, CAND[l][s]) for w, l in zip(d.window, d.level)]
    for s in ("S1", "S2"): d["verdict_" + s] = [verdict(r, s) for _, r in d.iterrows()]
    f = lambda m: "" if m is None else f"{(m - 1) // 12}-{(m - 1) % 12 + 1:02d}"; d["grad_window"] = ["Unknown" if w is None else "需继续就读" if w == (None, None) else f"{f(w[0])}..{f(w[1])}" for w in d.window]
    c = ["company", "level", "title", "cycle", "in_2027_cycle", "role", "target_role", "audience", "degree", "grad_window", "grad_S1", "grad_S2", "grad_S2next", "cpt_timing", "work_auth", "work_auth_note", "verdict_S1", "verdict_S2", "us_location", "read", "url"]
    d = d[c].sort_values(["level", "company", "title"]); d.to_csv(OUT / "eligibility.csv", index=False)
    q = d[d.in_2027_cycle]; rows = []
    for lv in ("Intern", "New Grad"):
        for lab, z in (("全部", q[q.level == lv]), ("目标角色", q[(q.level == lv) & q.target_role]), ("目标角色且学位可", q[(q.level == lv) & q.target_role & (q.degree == "Pass")])):
            for s, sn in (("S1", "May 2029"), ("S2", "Dec 2029")):
                rows.append(dict(level=lv, sample=lab, graduation=sn, postings=len(z), companies=z.company.nunique(), **{k: int((z["verdict_" + s] == k).sum()) for k in ("confirmed eligible", "confirmed ineligible", "Unknown")}, grad_pass=int((z["grad_" + s] == "Pass").sum()), grad_fail=int((z["grad_" + s] == "Fail").sum()), grad_unknown=int((z["grad_" + s] == "Unknown").sum()), auth_silent=int(z.work_auth_note.eq("岗位没有写").sum()), auth_fail=int((z.work_auth == "Fail").sum())))
        w = q[(q.level == lv) & q.target_role & (q.degree == "Pass") & (q.grad_S1 != "Unknown")]
        print(lv, "target role, degree pass, window stated:", len(w), "postings", w.company.nunique(), "companies | pass", {k: (int((w["grad_" + k] == "Pass").sum()), w[w["grad_" + k] == "Pass"].company.nunique()) for k in ("S1", "S2", "S2next")})
    r = pd.DataFrame(rows); r.to_csv(OUT / "eligibility_summary.csv", index=False); print(len(d), "postings,", len(F), "with full text"); print(r.to_string())

if __name__ == "__main__": main()
