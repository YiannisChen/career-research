"""When did each indicator turn, relative to computer-systems-design payrolls (NAICS 5415), in each hiring cycle?

This is a dating exercise on three or four episodes, not a statistical test. Search windows are fixed by hand below and printed in the output.
Monthly series are smoothed with a centred 3-month mean; the quarterly date is the first month of the quarter.
The turning point is the max or min inside the window; a turning point on the window's edge is reported as "none".
"""
import numpy as np, pandas as pd
from build_panel import load_panel
from series import OUT

REF = "CES6054150001"
# episode: (what turns in payrolls, payroll window, indicator window)
EP = {
    "dot-com recovery": ("trough", ("2002-01", "2005-06"), ("2000-10", "2005-06")),
    "GFC recovery": ("trough", ("2008-10", "2011-06"), ("2007-07", "2011-06")),
    "COVID recovery": ("trough", ("2020-02", "2021-06"), ("2020-02", "2021-06")),
    "2022-23 contraction": ("peak", ("2022-01", "2024-12"), ("2021-01", "2023-09")),
}
# series: (label, direction that is good for hiring)
# the policy rate is dated by the first move of the target, not by the extreme of a smoothed average
FIRST_MOVE = {"dot-com recovery": "2001-01", "GFC recovery": "2007-09", "COVID recovery": "2020-03", "2022-23 contraction": "2022-03"}
IND = {"FEDFUNDS": ("联邦基金利率", -1), "BAA10YM": ("Baa 信用利差", -1), "DRTSCILM": ("银行放贷标准", -1), "NASDAQCOM": ("Nasdaq 指数", 1), "CPROFIT": ("企业利润", 1), "B985RC1Q027SBEA": ("软件投资", 1),
       "QREV5415TUSY": ("5415 行业营收", 1), "TEMPHELPS": ("临时用工人数", 1), "JTS540099JOL": ("专业服务职位空缺", 1), "SWE_POSTINGS": ("软件岗位广告", 1), "PAYEMS": ("全部非农就业", 1)}

def turn(x, lo, hi, kind):
    """Date of the max (peak) or min (trough) in [lo, hi]; None when it sits on the edge, i.e. no turn inside the window."""
    m = x.index.to_series().diff().median().days < 40
    y = (x.rolling(3, center=True, min_periods=2).mean() if m else x)[lo:hi].dropna()
    if len(y) < 4 or y.index[0] > pd.Timestamp(lo) + pd.DateOffset(months=4): return None
    t = y.idxmax() if kind == "peak" else y.idxmin()
    return None if t in (y.index[0], y.index[-1]) else t

def months(a, b): return (b.year - a.year) * 12 + b.month - a.month

def main():
    p = load_panel(); rows = []
    for ep, (kind, rw, iw) in EP.items():
        t0 = turn(p[REF].dropna(), *rw, kind)
        for k, (lab, good) in IND.items():
            if k not in p: continue
            kd = kind if good == 1 else {"peak": "trough", "trough": "peak"}[kind]
            t = pd.Timestamp(FIRST_MOVE[ep]) if k == "FEDFUNDS" else turn(p[k].dropna(), *iw, kd)
            rows.append(dict(episode=ep, payroll_turn=kind, payroll_date=f"{t0:%Y-%m}", series_id=k, indicator=lab, indicator_turn=("first cut" if kind == "trough" else "first hike") if k == "FEDFUNDS" else kd, indicator_date=f"{t:%Y-%m}" if t is not None else "none in window", lead_months=months(t, t0) if t is not None else np.nan, window=f"{iw[0]}..{iw[1]}"))
    d = pd.DataFrame(rows); d.to_csv(OUT / "transmission_timing.csv", index=False)
    s = d.pivot(index="indicator", columns="episode", values="lead_months")[list(EP)]; print(s.loc[[v[0] for v in IND.values()]].to_string()); print(d.groupby("episode").payroll_date.first())
    # where each indicator stands now: change from its own latest low (or high) since 2022
    now = []
    for k, (lab, good) in IND.items():
        if k not in p: continue
        x = p[k].dropna()["2022-01":]; m = x.index.to_series().diff().median().days < 40; y = x.rolling(3).mean().dropna() if m else x
        worst = y.idxmin() if good == 1 else y.idxmax(); now.append(dict(series_id=k, indicator=lab, latest_month=f"{x.index[-1]:%Y-%m}", latest=round(x.iloc[-1], 2), worst_since_2022=f"{worst:%Y-%m}", worst_value=round(y[worst], 2), last_12m_change=round(x.iloc[-1] - x[x.index[-1] - pd.DateOffset(months=12)], 2) if x.index[-1] - pd.DateOffset(months=12) in x.index else np.nan))
    n = pd.DataFrame(now); y = p[REF].dropna(); n.loc[len(n)] = [REF, "5415 雇员人数", f"{y.index[-1]:%Y-%m}", y.iloc[-1], f"{y['2023-06':].idxmin():%Y-%m}", y["2023-06":].min(), round(y.iloc[-1] - y.iloc[-13], 1)]
    n.to_csv(OUT / "transmission_now.csv", index=False); print(n.to_string())
    # annual: VC against payroll growth in the same and following years, by VC series (never spliced)
    v = pd.read_csv(OUT / "vc_annual.csv"); g = 100 * np.log(p[REF]).diff(12); dec = {i.year: x for i, x in g.items() if i.month == 12}; dec[2026] = g.dropna().iloc[-1]
    r = []
    for s, q in v.groupby("series"):
        q = q.sort_values("year"); q["dv"] = 100 * np.log(q.vc_bn_usd).diff()
        for h in (-1, 0, 1, 2):
            z = pd.DataFrame({"x": q.dv.values, "y": [dec.get(a + h, np.nan) for a in q.year]}).dropna()
            r.append(dict(vc_series=s, payroll_growth_year_offset=h, n=len(z), corr=round(z.corr().iloc[0, 1], 2)))
    r = pd.DataFrame(r); r.to_csv(OUT / "vc_payroll_corr.csv", index=False); print(r.pivot(index="vc_series", columns="payroll_growth_year_offset", values="corr").to_string())

if __name__ == "__main__": main()
