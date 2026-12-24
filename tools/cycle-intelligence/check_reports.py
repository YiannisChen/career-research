"""Do the headline numbers in the reports still match the result tables? Each line rebuilds the text from the CSV and looks for it in the report."""
import re, sys
import pandas as pd
from series import OUT, ROOT

R = ROOT / "research/market-trends/cycle-intelligence"
t = lambda n, **k: pd.read_csv(OUT / f"{n}.csv", **k)
pct = lambda v, d=0: f"{'+' if v >= 0 else '−'}{abs(v):.{d}f}%"

def expected():
    e = t("eligibility_summary"); q = lambda s, g, lv="Intern": e[(e.level == lv) & (e["sample"] == s) & (e.graduation == g)].iloc[0]
    for g in ("May 2029", "Dec 2029"):
        a, b = q("目标角色", g), q("目标角色且学位可", g); k = ["confirmed eligible", "confirmed ineligible", "Unknown"]
        yield "decision-brief.md", f"| {g} | {a[k[0]]} | {a[k[1]]} | {a[k[2]]} |"
        for r in (a, b): yield "candidate-eligibility.md", f"{g} | {r.postings}（{r.companies} 家） | " + " | ".join(f"**{r[x]}**" if x == k[0] and r[x] == 0 and r is a else str(r[x]) for x in k) + " |"
        n = q("目标角色", g, "New Grad"); yield "candidate-eligibility.md", f"{g} | {n.postings}（{n.companies} 家） | " + " | ".join(str(n[x]) for x in k) + " |"
    a = q("目标角色", "May 2029"); yield "candidate-eligibility.md", f"{a.auth_silent} 份（{100 * a.auth_silent / a.postings:.0f}%）"
    d = t("eligibility"); w = d[d.in_2027_cycle & d.target_role & d.degree.eq("Pass") & d.level.eq("Intern") & d.grad_S1.ne("Unknown")]; c = {s: w[w["grad_" + s] == "Pass"] for s in ("S1", "S2", "S2next")}
    yield "candidate-eligibility.md", f"写明窗口的 {len(c['S1'])} / {len(w)} 份符合，{c['S1'].company.nunique()} 家 | {len(c['S2'])} / {len(w)} 份，{c['S2'].company.nunique()} 家"
    yield "candidate-eligibility.md", f"{len(c['S2next'])} / {len(w)} 份符合，{c['S2next'].company.nunique()} 家"
    s = t("sector_roles_by_sector").set_index("sector"); o = t("sector_roles_by_role"); f = "ai-sector-opportunities.md"; yield f, f"{int(s.companies.sum())} 家公司的官方招聘接口，共 {int(s.postings.sum()):,} 个"
    for k, l in (("AI infrastructure", "AI 基础设施"), ("AI application", "AI 应用公司"), ("Enterprise SaaS", "企业 SaaS"), ("Data and developer platforms", "数据与开发者平台")):
        x = s.loc[k]; yield f, f"| {l} | {x.postings:.0f} | {x.early_pct:.1f}% | {x.early_companies:.0f} / {x.companies:.0f} |"
    for k, l in (("AI application engineering", "AI Application Engineering"), ("Agentic systems", "Agentic Systems"), ("AI evaluation and observability", "AI Evaluation & Observability"), ("AI infrastructure", "AI Infrastructure"), ("Backend and distributed systems", "Backend & Distributed Systems"), ("Enterprise AI integration", "Enterprise AI Integration"), ("General and other SWE", "通用 SWE")):
        x = o[o.role == k].iloc[0]; yield f, f"| {l} | {x.postings:,.0f} | {x.early_non_phd:.0f} |"
    l = t("listing_same_company").set_index(["kind", "group"]).change_pct; n = t("listing_same_company").set_index(["kind", "group"]).companies
    for k, m in (("全部", "全部"), ("国防航天", "Defense and aerospace"), ("Big Tech", "Big Tech"), ("传统企业", "Traditional enterprise"), ("数据平台与 SaaS", "Data platforms and SaaS")): yield f, f"| {k} | {pct(l['new grad', m])}（{n['new grad', m]} 家） |"; yield f, f"{pct(l['intern', m])}（{n['intern', m]} 家）"
    x, y = l["new grad", "全部"], l["new grad", "全部，不含国防航天"]; z = l["intern", "全部"]
    yield "README.md", f"New Grad 软件条目 {pct(x)}，但不含国防航天只有 {pct(y)}；实习 {pct(z)}"; yield "leading-indicators.md", f"New Grad {pct(x)}（不含国防航天 {pct(y)}），实习 {pct(z)}"; yield "scenario-action-matrix.md", f"New Grad {pct(x)}（不含国防航天 {pct(y)}），实习 {pct(z)}"
    m = t("listing_timing"); m = m[(m.kind == "intern") & (m.group == "全部")].set_index("year"); j = m.loc[2026]; yield "leading-indicators.md", f"9 月 1 日 {j['by_09-01']:.0f}%，10 月 1 日 {j['by_10-01']:.0f}%，11 月 1 日 {j['by_11-01']:.0f}%"; yield "leading-indicators.md", f"{m['by_10-01'].min():.0f}%–{m['by_10-01'].max():.0f}%"
    p = t("listing_shares").set_index(["kind", "year"]).agent_llm_title_pct; yield f, f"由 {p['intern', 2025]}% 升到 {p['intern', 2026]}%，New Grad 由 {p['new grad', 2025]}% 升到 {p['new grad', 2026]}%"
    g = t("supply_segments"); g = g[g.year == "2028/29"].set_index("segment")
    for k in ("A 国际 CS 硕士，毕业", "A+B+C 合计"): yield "decision-brief.md", f"−{abs(g.loc[k].vs_2024_25_base_pct):.0f}%"
    a, b = g.loc["A 国际 CS 硕士，毕业"], g.loc["A+B+C 合计"]; yield "decision-brief.md", f"低 {abs(a.vs_2024_25_high_pct):.0f}%–{abs(a.vs_2024_25_low_pct):.0f}%"; yield "decision-brief.md", f"低 {abs(b.vs_2024_25_high_pct):.0f}%–{abs(b.vs_2024_25_low_pct):.0f}%"
    o = t("observations"); o = o[o.series_id == "CES6054150001"].set_index("observation_period").value; v = o.iloc[-1]
    yield "leading-indicators.md", f"{v:,.1f} 千人"; yield "decision-brief.md", f"同比 {pct(100 * (v / o.iloc[-13] - 1), 1)}"; yield "hiring-transmission.md", f"比高点低 {100 * (1 - v / o.max()):.1f}%"
    h = t("transmission_timing").pivot(index="indicator", columns="episode", values="lead_months"); c = ["dot-com recovery", "GFC recovery", "COVID recovery", "2022-23 contraction"]
    for k, lab in (("Nasdaq 指数", "Nasdaq"), ("Baa 信用利差", "Baa 信用利差"), ("临时用工人数", "临时用工人数"), ("专业服务职位空缺", "专业服务职位空缺")): yield "hiring-transmission.md", f"| {lab} | " + " | ".join(f"{h.loc[k, x]:.0f}" for x in c) + " |"
    r = t("vc_payroll_corr").pivot(index="vc_series", columns="payroll_growth_year_offset", values="corr"); u = r.loc["MoneyTree (PwC/NVCA/Thomson Reuters)"]; w = r.loc["PitchBook-NVCA 2017 Yearbook"]; yield "hiring-transmission.md", f"{u[0]:.2f}（1995–2015）和 {w[0]:.2f}（2004–16），次年降到 {u[1]:.2f} 和 {w[1]:.2f}"

def main():
    x = list(expected()); bad = [(f, s) for f, s in x if s not in (R / f).read_text(encoding="utf-8")]
    links = [(p.name, u) for p in R.glob("*.md") for u in re.findall(r"\]\((?!https?:|#)([^)#\s]+)", p.read_text(encoding="utf-8")) if not (p.parent / u).exists()] + [("README.md (root)", u) for u in re.findall(r"\]\((?!https?:|#)([^)#\s]+)", (ROOT / "README.md").read_text(encoding="utf-8")) if not (ROOT / u).exists()]
    for b in bad: print("MISMATCH", *b)
    for b in links: print("BROKEN LINK", *b)
    print(len(x) - len(bad), "of", len(x), "quoted figures match the tables;", len(links), "broken links"); sys.exit(bool(bad or links))

if __name__ == "__main__": main()
