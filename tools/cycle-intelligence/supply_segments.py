"""CS graduate flows by segment, AY 2022/23 to 2029/30: who actually enters the US entry-level market next to this candidate?

Segments: (A) international CS master's, (B) other CS master's, (C) CS bachelor's (about 6% of S&E bachelor's go to temporary visa holders, not split here).
All numbers after the anchor year are scenario arithmetic from enrolment changes, in thousands of degrees. Degrees are not job seekers and not software engineers.
"""
import itertools
import pandas as pd
from cohort_model import WEIGHTS, comp
from series import OUT

# NSF 26-308: first-time full-time master's students on temporary visas, science, engineering and health, by fall (thousands)
E = {2020: 22.381, 2021: 64.825, 2022: 74.913, 2023: 78.309, 2024: 61.263}
E25 = -.256                                       # Open Doors 2026 table 2: new international graduate students, fall 2025
SCEN = {"further contraction": (-.20, -.20, -.10, 0.), "base": (-.15, -.05, 0., 0.), "rebound": (-.10, .10, .15, .05)}   # falls 2026-2029; 2026 anchor: IIE snapshot -15%
MS23, INTL = 77.223, {"low": .45, "base": .50, "high": .55}                  # NSB 2026: CS master's 2023, temporary visa holders "about half"
BS23 = 114.078                                                               # NSB 2026: CS bachelor's 2023
UG = {2022: .104, 2023: .094, 2024: .050, 2025: -.081, 2026: -.124}          # Clearinghouse: 4-year CS enrolment, change by fall
UGF = {"further contraction": (-.10, -.05), "base": (-.05, 0.), "rebound": (0., .05)}     # falls 2027 and 2028, assumed
STAY = .756                                                                  # Clemens, Neufeld, Nice: STEM master's still in the US one year out, SEVIS 2018-22 average

def run():
    rows = []
    for sn, wn, sh in itertools.product(SCEN, WEIGHTS, INTL):
        e = E | {2025: E[2024] * (1 + E25)}
        for i, g in enumerate(SCEN[sn]): e[2026 + i] = e[2025 + i] * (1 + g)
        c = {t: comp(e, t, WEIGHTS[wn]) for t in range(2022, 2030)}
        ug = UG | dict(zip((2027, 2028), UGF[sn])); bs = {2022: BS23}
        for t in range(2023, 2030): bs[t] = bs[t - 1] * (1 + (ug[t - 1] + ug.get(t - 2, ug[t - 1])) / 2)      # degrees follow enrolment one to two falls earlier
        for t in range(2022, 2030):
            a = MS23 * INTL[sh] * c[t] / c[2022]; b = MS23 * (1 - INTL[sh]); y = f"{t}/{t + 1 - 2000}"
            for k, v in (("A 国际 CS 硕士，毕业", a), ("A 国际 CS 硕士，毕业一年后仍在美国", a * STAY), ("B 其他 CS 硕士，毕业（假设不变）", b), ("C CS 本科，毕业", bs[t]), ("A+B+C 合计", a + b + bs[t])): rows.append((k, y, sn, wn, sh, v))
    return pd.DataFrame(rows, columns=["segment", "year", "scenario", "weights", "intl_share", "thousand"])

def main():
    d = run(); base = d[(d.scenario == "base") & (d.weights == "base") & (d.intl_share == "base")].set_index(["segment", "year"]).thousand
    s = d.groupby(["segment", "year"], sort=False).thousand.agg(low="min", high="max"); s["base"] = base
    # change against AY 2024/25 is computed inside each run, then ranged: ratio of ranges would overstate the spread
    k = d.pivot_table(index=["segment", "scenario", "weights", "intl_share"], columns="year", values="thousand"); r = k.div(k["2024/25"], axis=0).sub(1).mul(100).reset_index().melt(["segment", "scenario", "weights", "intl_share"], var_name="year", value_name="chg")
    g = r.groupby(["segment", "year"]).chg.agg(["min", "max"]); s["vs_2024_25_low_pct"], s["vs_2024_25_high_pct"] = g["min"], g["max"]; s["vs_2024_25_base_pct"] = 100 * (s.base / [base[(i[0], "2024/25")] for i in s.index] - 1)
    s = s.round(1).reset_index(); s["status"] = ["anchor" if y == "2022/23" else "model from observed enrolment" if y <= "2025/26" else "scenario" for y in s.year]; s.to_csv(OUT / "supply_segments.csv", index=False); print(s.to_string())

if __name__ == "__main__": main()
