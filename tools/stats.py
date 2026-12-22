"""Print and save the distributions used in the reports. Core = SWE, AI or MLE roles that BS or MS students can apply to (PhD-only and research roles are excluded)."""
import collections, json
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"; F = json.loads((D / "raw/final.json").read_text()); C = collections.Counter
I = [r for r in F if r["level"] == "Intern"]; core = [r for r in I if r["audience"] != "PhD" and not r["role"].startswith(("Research", "Data Science"))]
def fam(r): return "AI / MLE" if r["role"].startswith(("MLE", "AI ")) else "SWE"
def tab(L, k): return C(r[k] for r in L).most_common()
def skills(L): c = C(s for r in L for s in r["skills"]); return [(k, v, round(100 * v / len(L))) for k, v in c.most_common()]
S = dict(intern=len(I), intern_companies=len({r["company"] for r in I}), core=len(core), core_companies=len({r["company"] for r in core}), new_grad=sum(r["level"] == "New Grad" for r in F), experienced=sum(r["level"] == "Experienced" for r in F))
for k in ("role", "audience", "cycle", "sponsorship", "status", "src", "hiring", "theme"): S[k] = tab(I, k); S["core_" + k] = tab(core, k)
S["skills_all"] = skills(I); S["skills_core"] = skills(core); S["skills_core_swe"] = skills([r for r in core if fam(r) == "SWE"]); S["skills_core_ai"] = skills([r for r in core if fam(r) != "SWE"]); S["n_core_swe"] = sum(fam(r) == "SWE" for r in core)
S["skills_experienced"] = skills([r for r in F if r["level"] == "Experienced"]); S["skills_new_grad"] = skills([r for r in F if r["level"] == "New Grad"])
# equal weight per company, so companies with many postings do not dominate
co = collections.defaultdict(list); [co[r["company"]].append(r) for r in core]
S["skills_core_by_company"] = sorted(((s, sum(any(s in r["skills"] for r in L) for L in co.values())) for s, _, _ in S["skills_core"]), key=lambda x: -x[1])
def req(L): L = [r for r in L if r.get("skills_req")]; c = C(s for r in L for s in set(r["skills_req"]) | set(r["skills_pref"] or [])); q = C(s for r in L for s in r["skills_req"]); return dict(n=len(L), any=[(k, v, round(100 * v / len(L)), q[k]) for k, v in c.most_common()])
S["reqsection_core"] = req(core); S["reqsection_core_swe"] = req([r for r in core if fam(r) == "SWE"]); S["reqsection_core_ai"] = req([r for r in core if fam(r) != "SWE"])
S["pay_known"] = sum(r["pay"] != "Unknown" for r in I); S["grad_known"] = sum(r["grad"] != "Unknown" for r in I); S["posted_known"] = sum(r["posted"] not in ("Unknown", "") for r in I)
(D / "stats.json").write_text(json.dumps(S, ensure_ascii=False, indent=1))
if __name__ == "__main__":
    for k, v in S.items(): print(k, v)
