"""International graduate entrants -> completions -> OPT stock. An index model for scenarios, not a head-count forecast of CS job seekers.

completions(AY t/t+1) = W0*entrants(fall t) + W1*entrants(fall t-1) + W2*entrants(fall t-2)      W = assumed timing, see WEIGHTS
OPT stock(year t/t+1) = a*completions(AY t-1/t) + b*[completions(AY t-2/t-1) + completions(AY t-3/t-2)]
a, b are calibrated on ONE year (2025/26) and checked on the only other published split year (2024/25) and the 2026/27 snapshot.
"""
import numpy as np, pandas as pd
from series import OUT

# Open Doors 2026, Table 2: new international GRADUATE students, all fields, master's + doctoral, by fall of entry (thousands)
NEW = {2016: 124.888, 2017: 117.960, 2018: 119.828, 2019: 120.332, 2020: 66.082, 2021: 146.526, 2022: 168.920, 2023: 176.084, 2024: 150.536, 2025: 112.004}
# NCES Digest tables 323.30: CS (CIP 11) master's awarded to US nonresidents (thousands), by academic year start
NCES = {2014: 17.352, 2015: 25.308, 2016: 30.073, 2017: 28.818, 2018: 25.961, 2019: 29.209, 2020: 28.810, 2021: 22.891}
OPT = {2024: (187.749, 106.504), 2025: (196.159, 139.626)}   # Open Doors 2026 Table 3: (post-completion OPT, STEM OPT)
WEIGHTS = {"base": (.15, .65, .20), "faster": (.25, .65, .10), "slower": (.05, .60, .35)}
# growth in new entrants for fall 2026, 2027, 2028. 2026 anchor = Fall 2026 Snapshot (-15% new, all levels); later years are assumptions
SCEN = {"further contraction": (-.20, -.20, -.10), "base": (-.15, -.05, 0.), "rebound": (-.10, .10, .15)}

def comp(e, t, w): return w[0] * e[t] + w[1] * e[t - 1] + w[2] * e[t - 2]

def main():
    rows, chk = [], []
    for wn, w in WEIGHTS.items():
        c = {t: comp(NEW, t, w) for t in range(2018, 2026)}
        for t in (2019, 2020, 2021): chk.append(dict(check="NCES CS nonresident master's, yoy %", weights=wn, year=f"{t}/{t+1-2000}", model=100 * (c[t] / c[t - 1] - 1), actual=100 * (NCES[t] / NCES[t - 1] - 1)))
        a = OPT[2025][0] / c[2024]; b = OPT[2025][1] / (c[2023] + c[2022])
        chk.append(dict(check="post-completion OPT, thousand", weights=wn, year="2024/25", model=a * c[2023], actual=OPT[2024][0]))
        chk.append(dict(check="STEM OPT, thousand", weights=wn, year="2024/25", model=b * (c[2022] + c[2021]), actual=OPT[2024][1]))
        for sn, g in SCEN.items():
            e = dict(NEW)
            for i, x in enumerate(g): e[2026 + i] = e[2025 + i] * (1 + x)
            c2 = {t: comp(e, t, w) for t in range(2018, 2029)}
            for t in range(2021, 2029): rows.append(dict(metric="completions index (AY 2024/25 = 100)", weights=wn, scenario=sn, year=f"{t}/{t+1-2000}", value=100 * c2[t] / c2[2024], status="model from observed entrants" if t <= 2025 else "scenario"))
            for t in range(2024, 2030):
                v = a * c2[t - 1] + b * (c2[t - 2] + c2[t - 3])
                rows.append(dict(metric="OPT stock, all fields, thousand", weights=wn, scenario=sn, year=f"{t}/{t+1-2000}", value=v, status="calibration/check" if t <= 2025 else "scenario"))
    d, k = pd.DataFrame(rows), pd.DataFrame(chk)
    s = d.groupby(["metric", "year", "status"], sort=False).value.agg(low="min", high="max").reset_index()
    s["base"] = [d[(d.metric == r.metric) & (d.year == r.year) & (d.weights == "base") & (d.scenario == "base")].value.iloc[0] for r in s.itertuples()]
    d.round(1).to_csv(OUT / "cohort_scenarios.csv", index=False); k.round(1).to_csv(OUT / "cohort_checks.csv", index=False); s.round(1).to_csv(OUT / "cohort_summary.csv", index=False)
    print(s.round(1).to_string()); print(k.round(1).to_string())

if __name__ == "__main__": main()
