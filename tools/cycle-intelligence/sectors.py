"""Who hires juniors, and for which AI-era roles? Full-text snapshot of 97 company boards (US engineering titles), one day only.

Big Tech boards (Google, Microsoft, Amazon, Meta, Apple, NVIDIA) and most Workday employers are NOT in this snapshot, so "Big Tech" is not measured here.
Level is read from the title; required experience is the first "N+ years" in the text. A snapshot cannot show growth.
"""
import json, re, sys
import pandas as pd
from series import OUT, ROOT
sys.path.insert(0, str(ROOT / "tools"))
import build_jobs as b
from us_geo import us_posting

# first match wins, so narrow roles come before broad ones
ROLES = [("Agentic systems", r"\bagent(s|ic)?\b(?! (success|experience|support))|multi-agent"),
         ("AI evaluation and observability", r"\beval(s|uation|uations)?\b|observab|model quality|ai (quality|safety|reliab)|monitoring|red.?team"),
         ("AI infrastructure", r"inference|gpu|accelerat|training (infra|platform|system)|ml (infra|platform|system)|ai (infra|platform|compute|cloud)|machine learning (infra|platform)|kernel|compiler|cluster|hpc|model serving|performance"),
         ("Enterprise AI integration", r"forward.?deployed|deployment (engineer|strateg)|solutions? (engineer|architect)|implementation|customer engineer|integration|deployed engineer|applied ai architect"),
         ("AI application engineering", r"\bai\b|\bllm|genai|generative|applied (ai|ml)|machine learning|\bml\b|\bnlp\b"),
         ("Backend and distributed systems", r"back.?end|distributed|infrastructure|platform|database|storage|data engineer|\bsre\b|reliability|cloud|api|systems|core"),
         ("General and other SWE", r"software|full.?stack|front.?end|developer|\bswe\b|member of technical staff|product engineer|mobile|ios|android")]
ENG = re.compile(r"engineer|developer|\bswe\b|\bsde\b|member of technical staff|architect|scientist|programmer", re.I)
NOT = re.compile(r"mechanical|electrical|hardware|manufactur|civil|facilit|quality|supply|sales(?!force)|account|recruit|construction|process engineer|test technician|network engineer|chip|asic|silicon|optical|thermal|structural|field engineer|power |avionics|propulsion|industrial|firmware|biolog|chemi|clinical|surg|financial|business|analytics|data scientist|support engineer|low observables|radar|\brf\b|mission systems|test & evaluation|high school|resident solutions|senior/junior|manager|director|head of|\bvp\b", re.I)
SENIOR = re.compile(r"senior|\bsr\b|staff(?! ?,? software engineer intern)|principal|\blead\b|distinguished|\bfellow\b|\biii\b|\biv\b|\bl[5-8]\b|expert", re.I)
YEARS = re.compile(r"(\d{1,2})\s*(?:\+|(?:\s*(?:-|–|to)\s*\d{1,2}))?\s*(?:or more )?years?(?:’|')?\s*(?:of)?[^.\n]{0,60}(?:experience|engineering|software|industry|building|develop)", re.I)

def level(t): return "Intern" if b.INT.search(t) else "New Grad / Early career" if b.NG.search(t) or re.search(r"entry.level|junior|\bjr\b|associate (software|engineer)", t, re.I) else "Senior+" if SENIOR.search(re.sub(r"member of technical staff", "", t, flags=re.I)) else "未写级别"

def main():
    sec = {c: r.sector for r in pd.read_csv(OUT / "company_sectors.csv").itertuples() for c in r.company.split(";")}; rows, seen = [], set()
    for f in sorted(b.RAW.glob("board_*.json")):
        for j in json.loads(f.read_text()):
            t = j["title"]
            if not (ENG.search(t) or b.INT.search(t) and b.TECH.search(t)) or NOT.search(t) or not us_posting(t, j["loc"] or ""): continue
            role = next((r for r, p in ROLES if re.search(p, t, re.I)), None); k = (j["company"], re.sub(r"\W+", " ", t.lower()).strip())
            if not role or k in seen: continue
            seen.add(k); m = YEARS.search(j["text"] or ""); y = int(m[1]) if m and int(m[1]) <= 20 else None; l = level(t)
            rows.append(dict(sector=sec.get(j["company"], "UNMAPPED"), company=j["company"], role=role, level=l, years=y, phd=bool(re.search(r"ph\.?d", t, re.I)) and not re.search(r"\b(BS|MS|master|bachelor)", t, re.I), llm=bool(re.search(r"\bLLMs?\b|large language model|agentic|\bRAG\b|generative AI", j["text"] or "", re.I)), sponsor=b.spon(j["text"] or "")[0] if l in ("Intern", "New Grad / Early career") else ""))
    if not rows: print("no raw boards; keeping the committed tables"); return
    d = pd.DataFrame(rows); assert "UNMAPPED" not in set(d.sector), d[d.sector == "UNMAPPED"].company.unique()
    d["early"] = d.level.isin(["Intern", "New Grad / Early career"]); d["open_to_2y"] = d.early | (d.level.eq("未写级别") & (d.years <= 2))
    def agg(g): return pd.Series(dict(postings=len(g), companies=g.company.nunique(), intern=int((g.level == "Intern").sum()), new_grad=int(g.level.str.startswith("New").sum()), early_companies=g[g.early].company.nunique(), early_pct=100 * g.early.mean(), early_non_phd=int((g.early & ~g.phd).sum()), early_non_phd_no_citizen_rule=int((g.early & ~g.phd & ~g.sponsor.str.startswith("限")).sum()), early_non_phd_text_llm=int((g.early & ~g.phd & g.llm).sum()), unlevelled_le2y=int((~g.early & g.open_to_2y).sum()), senior_pct=100 * g.level.eq("Senior+").mean(), median_years=g.years.median(), years_known_pct=100 * g.years.notna().mean(), text_mentions_llm_pct=100 * g.llm.mean()))
    for by, n in (("sector", "sector_roles_by_sector"), ("role", "sector_roles_by_role"), (["sector", "role"], "sector_roles_cross")):
        x = d.groupby(by).apply(agg, include_groups=False).round(1); x.to_csv(OUT / f"{n}.csv"); print(x.to_string() if n != "sector_roles_cross" else "")
    c = d[d.early & ~d.phd].groupby(["sector", "company"]).size().sort_values(ascending=False); print(c.head(40).to_string()); z = d.groupby("sector").apply(lambda g: g.groupby("company").early.sum().max() / max(g.early.sum(), 1), include_groups=False); print("largest company's share of early postings\n", z.round(2).to_string())

if __name__ == "__main__": main()
