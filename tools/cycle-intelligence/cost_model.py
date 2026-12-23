"""RQ7: sensitivity of the net return of the US master's path. Real 2026-27 prices, monthly cash flow, Sept 2027 to Dec 2032 (36 months after a Dec 2029 graduation, the length of OPT plus the STEM extension).

US path minus staying in China. The horizon is extended to 2034 and 2037 as a sensitivity; that needs work authorisation beyond OPT, which is not assumed to be likely. Every input is in cost_inputs.csv; replace assumptions there and rerun.
Taxes are simplified: single filer, wages only, 2026 schedules held constant, no treaty benefit, no itemised deductions. Not tax advice.
"""
import itertools
import numpy as np, pandas as pd
from series import OUT

I = pd.read_csv(OUT / "cost_inputs.csv").set_index("item"); BASE = I.base.astype(float).to_dict()
T0, END = pd.Period("2027-09"), pd.Period("2032-12")
FED = [(0, .10), (12400, .12), (50400, .22), (105700, .24), (201775, .32), (256225, .35), (640600, .37)]                       # IRS, 2026
CA = [(0, .01), (11079, .02), (26264, .04), (41452, .06), (57542, .08), (72724, .093), (371479, .103), (445771, .113), (742953, .123)]   # FTB, 2025
CN = [(0, .03), (36000, .10), (144000, .20), (300000, .25), (420000, .30), (660000, .35), (960000, .45)]
BUDGET_CNY = 1_200_000

def bracket(x, B):
    x = max(x, 0); return sum((min(x, hi) - lo) * r for (lo, r), hi in zip(B, [b[0] for b in B[1:]] + [np.inf]) if x > lo)

def us_net(w, year):
    """Annual take-home. An F-1 student who arrives in 2027 is a nonresident for tax through 2031: no standard deduction, no Social Security or Medicare tax."""
    nra = year <= 2031; fed = bracket(w - (0 if nra else 16100), FED); fica = 0 if nra else .0765 * w      # wages stay under the Social Security wage base in every case here
    return w - fed - max(bracket(w - 5706, CA) - 153, 0) - .013 * w - fica

def cn_net(w):
    s = .175 * w; return w - s - bracket(w - s - 60000, CN)              # 10.5% social insurance + 7% housing fund, no contribution cap

def search_cost(v, g, start):
    """Living cost while looking for work, same rule in every scenario: US costs for the first 3 months (the 90-day OPT unemployment limit), China costs after that."""
    n = (start - g).n - 1; return np.array([v["living_per_month"] if i < 3 else v["cn_living_per_month"] / v["fx"] for i in range(n)])

def path(v, grad="2029-12", us_job=True, job_gap=0, coop=True, intern=True, end=END):
    end = pd.Period(end, "M")
    """Monthly USD flows for the US path and for the alternative."""
    m = pd.period_range(T0, end, freq="M"); us, cn = pd.Series(0., m), pd.Series(0., m); g = pd.Period(grad); tl = pd.Series("", m)
    tuition = v["tuition_per_credit"] * v["credits"] * (1 - v["scholarship"])
    terms = [pd.Period(x) for x in ("2027-09", "2028-01", "2028-09", "2029-01" if grad == "2029-05" else ("2029-09" if coop else "2029-01"))]
    for t in terms: us[t] -= tuition / 4 * (1 + v["strf_per_1000"] / 1000)
    us[T0] -= v["international_fee_once"] + v["travel_visa_setup"]
    for y in ("2027-09", "2028-09", "2029-09"):
        if pd.Period(y) <= g:
            part = min((g - pd.Period(y)).n + 1, 12) / 12; us[pd.Period(y)] -= v["health_plan_per_year"] * part + v["health_fee_per_year"] + (v["books_per_year"] if y != "2029-09" or grad != "2029-05" else 0)
    us[m <= g] -= v["living_per_month"]
    pay = v["internship_hourly"] * 40; work = {}
    if intern: work[2028] = [pay * v["internship_weeks"], pd.period_range("2028-06", periods=3, freq="M")]
    if coop and grad == "2029-12": work[2029] = [pay * v["coop_weeks"], pd.period_range("2029-02", periods=6, freq="M")]
    for y, (w, ms) in work.items(): us[ms] += us_net(w, y) / len(ms)
    start = g + 1 + job_gap; after = m[m >= start]
    if us_job:
        us[pd.Period("2029-06") if grad == "2029-05" else pd.Period("2029-11")] -= v["opt_fee_initial"]; us[min(g + 12, end)] -= v["opt_fee_stem"]
        us[m[(m > g) & (m < start)]] -= search_cost(v, g, start)
        for t in after:
            k = (t - start).n // 12; w = v["us_salary"] * (1 + v["us_real_raise"]) ** k; us[t] += us_net(w, t.year) / 12 - v["living_per_month"]
    else:
        us[m[(m > g) & (m < start)]] -= search_cost(v, g, start)
        for t in after:
            k = (t - start).n // 12; w = v["cn_salary"] * (1 + v["cn_return_premium"]) * (1 + v["cn_real_raise"]) ** k; us[t] += (cn_net(w) / 12 - v["cn_living_per_month"]) / v["fx"]
    for i, t in enumerate(m): cn[t] = (cn_net(v["cn_salary"] * (1 + v["cn_real_raise"]) ** (i // 12)) / 12 - v["cn_living_per_month"]) / v["fx"]
    return us, cn

def summary(v, **k):
    us, cn = path(v, **k); d = (1 + v["real_discount"]) ** (-np.arange(len(us)) / 12); dif = us - cn; g = pd.Period(k.get("grad", "2029-12")); c = dif.cumsum()
    pay = c.index[(c >= 0) & (c.index > g)]; cost = us[us.index <= g]
    return dict(study_cash_need=-cost.cumsum().min(), net_outlay_to_graduation=-cost.sum(), forgone_china_savings=cn[cn.index <= g].sum(), npv=float((dif * d).sum()), payback=str(pay[0]) if len(pay) else f"not by {us.index[-1]}")

def breakeven_salary(v, **k):
    lo, hi = 20000., 400000.
    for _ in range(50):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if summary(v | {"us_salary": mid}, **k)["npv"] < 0 else (lo, mid)
    return hi if hi < 399000 else np.nan

def breakeven_share(v, **k):
    """Share of outcomes with a US job at which the weighted NPV is zero, against returning to China after a six-month search. A threshold, not a probability estimate."""
    a = summary(v, us_job=True, **k)["npv"]; b = summary(v, us_job=False, job_gap=6, **{x: y for x, y in k.items() if x != "job_gap"})["npv"]
    return np.nan if a <= 0 else (0. if b >= 0 else -b / (a - b))

FEE = {"opt_fee_initial": 70000., "opt_fee_stem": 30000.}
def scenarios():
    B = BASE; hi, lo = I.favourable.astype(float).to_dict(), I.unfavourable.astype(float).to_dict()
    return {"Base: 25% scholarship, internship and co-op, US job": (B, {}), "15% scholarship": (B | {"scholarship": .15}, {}), "No scholarship": (B | {"scholarship": 0.}, {}), "May 2029 graduation, no co-op": (B, dict(grad="2029-05", coop=False)),
            "No co-op, same December 2029 graduation": (B, dict(coop=False)), "No internship, no co-op": (B, dict(coop=False, intern=False)), "US job starts 3 months late": (B, dict(job_gap=3)), "US salary at the NACE average": (B | {"us_salary": 94212.}, {}),
            "OPT fees fully passed to the student": (B | FEE, {}), "OPT fees half passed on": (B | {k: x / 2 for k, x in FEE.items()}, {}), "No US job, back in China after 6 months": (B, dict(us_job=False, job_gap=6)),
            "No internship, no co-op, no US job": (B, dict(coop=False, intern=False, us_job=False, job_gap=6)), "All inputs favourable": (hi, {}), "All inputs unfavourable, OPT fees passed on, US job": (lo, {})}

def main():
    rows = []
    for n, (v, k) in scenarios().items():
        s = summary(v, **k); rows.append(dict(scenario=n, **s, npv_to_2034=summary(v, **k, end="2034-12")["npv"], npv_to_2037=summary(v, **k, end="2037-12")["npv"], cash_need_cny=s["study_cash_need"] * v["fx"], share_of_budget=s["study_cash_need"] * v["fx"] / BUDGET_CNY, breakeven_us_salary=breakeven_salary(v, **k) if k.get("us_job", True) else np.nan, breakeven_us_job_share=breakeven_share(v, **k) if k.get("us_job", True) else np.nan))
    s = pd.DataFrame(rows); s.round(3).to_csv(OUT / "cost_scenarios.csv", index=False)
    b = summary(BASE)["npv"]; t = []
    for it in I.index:                                    # one at a time, over the documented range
        a, u = (summary(BASE | {it: float(I.loc[it, c])})["npv"] for c in ("favourable", "unfavourable"))
        if a != u: t.append(dict(item=it, favourable=I.loc[it, "favourable"], unfavourable=I.loc[it, "unfavourable"], npv_favourable=a, npv_unfavourable=u, swing=a - u, evidence=I.loc[it, "evidence"]))
    for n, f, u in (("fx: CNY 10% weaker / stronger", {"fx": 6.703 * 1.1}, {"fx": 6.703 * .9}), ("real_discount 0% / 10%", {"real_discount": 0.}, {"real_discount": .10})): a, c = summary(BASE | f)["npv"], summary(BASE | u)["npv"]; t.append(dict(item=n, favourable=list(f.values())[0], unfavourable=list(u.values())[0], npv_favourable=a, npv_unfavourable=c, swing=a - c, evidence="assumption"))
    t = pd.DataFrame(t).sort_values("swing", ascending=False, key=abs); t.round(1).to_csv(OUT / "cost_sensitivity.csv", index=False)
    g = []
    for end, cs, us, fee in itertools.product(("2032-12", "2034-12", "2037-12"), (91000, 128166, 160000, 248752, 350000), (94212, 125000, 150000), (0, 1)):
        v = BASE | {"cn_salary": float(cs), "us_salary": float(us)} | (FEE if fee else {}); g.append(dict(horizon=end, cn_salary_cny=cs, us_salary=us, opt_fees_passed_on=bool(fee), npv_us_job=summary(v, end=end)["npv"], npv_no_us_job=summary(v, us_job=False, job_gap=6, end=end)["npv"], breakeven_us_job_share=breakeven_share(v, end=end)))
    g = pd.DataFrame(g); g.round(3).to_csv(OUT / "cost_grid.csv", index=False)
    pd.set_option("display.width", 240, "display.max_columns", 30, "display.max_colwidth", 60); print(s.round(2).to_string()); print("base npv", round(b)); print(t.round(0).to_string()); print(g.round(2).to_string())

if __name__ == "__main__": main()
