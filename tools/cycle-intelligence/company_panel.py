"""RQ6: do company and industry demand indicators add anything to a simple employment baseline, and to interest rates?

Company part (annual): x_t from the 10-K for fiscal year t -> y = log headcount growth over fiscal year t+1.
Industry part (quarterly releases, monthly origins): same out-of-sample design as backtest.oos.
Headcount is global and covers all occupations. The 27 firms are large listed survivors, not a random sample.
"""
import warnings
import numpy as np, pandas as pd, statsmodels.api as sm
from backtest import dm, features, outc, pred
from build_panel import load_panel
from series import OUT, S

warnings.filterwarnings("ignore")
WAREHOUSE = {"AMZN"}                                    # headcount is mostly logistics
# fiscal years whose headcount change is mainly a deal or a spin-off (analyst judgement, from company history)
DEALS = {("MSFT", 2014), ("MSFT", 2015), ("MSFT", 2016), ("GOOGL", 2012), ("GOOGL", 2013), ("GOOGL", 2014), ("EBAY", 2011), ("EBAY", 2015), ("EBAY", 2020), ("EBAY", 2021), ("IBM", 2015), ("IBM", 2021),
         ("ORCL", 2010), ("ORCL", 2023), ("CRM", 2020), ("CRM", 2022), ("PANW", 2026), ("DASH", 2022), ("DASH", 2025)}
X = {"AR": ["hc"], "AR+Revenue": ["hc", "rev"], "AR+Margin": ["hc", "margin", "d_margin"], "AR+R&D": ["hc", "rnd"], "AR+CapEx": ["hc", "capex"], "AR+Rate": ["hc", "d_ff"],
     "AR+Revenue+Margin": ["hc", "rev", "margin", "d_margin"], "AR+Revenue+Margin+Rate": ["hc", "rev", "margin", "d_margin", "d_ff"]}

def company_table(p):
    a = pd.read_csv(OUT / "company_annual.csv", parse_dates=["fiscal_year_end"]).pivot_table(index=["ticker", "fiscal_year_end"], columns="metric", values="value_usd").reset_index()
    h = pd.read_csv(OUT / "company_headcount.csv", parse_dates=["fiscal_year_end"]).rename(columns={"fiscal_year_end": "hc_date"})
    rows = []
    for t, g in h.groupby("ticker"):                   # source dates can differ from the filing by a few days
        f = a[a.ticker == t].sort_values("fiscal_year_end"); g = g.sort_values("hc_date")
        rows.append(pd.merge_asof(g, f.drop(columns="ticker"), left_on="hc_date", right_on="fiscal_year_end", direction="nearest", tolerance=pd.Timedelta(days=45)))
    d = pd.concat(rows).sort_values(["ticker", "hc_date"]); d["fy"] = d.hc_date.dt.year; G = d.groupby("ticker")
    gap = G.hc_date.diff().dt.days; ok = gap.between(340, 395)
    lg = lambda c: (100 * (np.log(d[c].where(d[c] > 0)) - np.log(G[c].shift(1).where(lambda v: v > 0)))).where(ok)
    d["hc"], d["rev"], d["rnd_g"], d["capex_g"] = lg("employees"), lg("revenue"), lg("rnd"), lg("capex")
    d["margin"] = 100 * d.op_income / d.revenue; d["d_margin"] = d.margin - G.margin.shift(1) if "margin" in d else np.nan
    d["d_margin"] = (d.margin - d.groupby("ticker").margin.shift(1)).where(ok)
    ff = p.FEDFUNDS; m = d.hc_date.dt.to_period("M").dt.to_timestamp()
    d["d_ff"] = [ff.get(x, np.nan) - ff.get(x - pd.DateOffset(months=12), np.nan) for x in m]
    d["deal"] = [(t, y) in DEALS for t, y in zip(d.ticker, d.fy)]
    d = d.drop(columns=["rnd", "capex"]).rename(columns={"rnd_g": "rnd", "capex_g": "capex"}); G = d.groupby("ticker")
    d["y"] = G.hc.shift(-1); d["y_date"] = G.hc_date.shift(-1); d["y_deal"] = G.deal.shift(-1).fillna(False).astype(bool)
    return d.reset_index(drop=True)

def sample(d, deals=False, amzn=False):
    q = d if amzn else d[~d.ticker.isin(WAREHOUSE)]
    return q if deals else q[~q.y_deal & ~q.deal]

def by_year(y, X_, year):
    """OLS with errors clustered by calendar year: firms share the same macro shocks, so years are the real sample size."""
    m = sm.OLS(y, sm.add_constant(X_)).fit(cov_type="cluster", cov_kwds={"groups": year.values}); return m

def regressions(d):
    rows = []
    for name, q in {"main": sample(d), "with deal years": sample(d, True), "targets to 2021": sample(d)[lambda v: v.y_date < "2022-01-01"], "targets from 2022": sample(d)[lambda v: v.y_date >= "2022-01-01"]}.items():
        for x in ("hc", "rev", "margin", "d_margin", "rnd", "capex", "d_ff"):
            e = q.dropna(subset=["y", "hc", x]).copy(); yr = e.y_date.dt.year
            for spec, c in (("alone", [x]), ("with AR", ["hc", x])):
                if x == "hc" and spec == "with AR": continue
                m = by_year(e.y, e[c], yr); k = yr.nunique()
                rows.append(dict(sample=name, predictor=x, spec=spec, n=len(e), firms=e.ticker.nunique(), years=k, slope=m.params[x], se_year_cluster=m.bse[x], t=m.tvalues[x], r2=m.rsquared, corr=e.y.corr(e[x])))
            if x != "d_ff":                            # within-year comparison: which firms hire more, holding the macro year fixed
                w = e.assign(yy=e.y - e.groupby(yr).y.transform("mean"), xx=e[x] - e.groupby(yr)[x].transform("mean")); m = by_year(w.yy, w[["xx"]], yr)
                rows.append(dict(sample=name, predictor=x, spec="within year", n=len(e), firms=e.ticker.nunique(), years=yr.nunique(), slope=m.params["xx"], se_year_cluster=m.bse["xx"], t=m.tvalues["xx"], r2=m.rsquared, corr=w.yy.corr(w.xx)))
    return pd.DataFrame(rows)

def company_oos(d, first=2015, min_train=60, **kw):
    """Origin = 75 days after fiscal year end t (10-K is out). Train only on targets whose own 10-K was out by then."""
    q = sample(d, **kw).dropna(subset=["y", "hc", "rev", "margin", "d_margin", "rnd", "capex", "d_ff"]); lag = pd.Timedelta(days=75); rows = []
    for _, r in q[q.y_date.dt.year >= first].iterrows():
        tr = q[q.y_date + lag <= r.hc_date + lag]
        if len(tr) < min_train: continue
        o = dict(ticker=r.ticker, target_fy=r.y_date.year, actual=r.y, n_train=len(tr)); o["No change"] = 0.; o["Historical mean"] = tr.y.mean()
        for m, c in X.items():
            b = np.linalg.lstsq(np.column_stack([np.ones(len(tr)), tr[c]]), tr.y, rcond=None)[0]; o[m] = b[0] + r[c].values.astype(float) @ b[1:]
        rows.append(o)
    return pd.DataFrame(rows)

def score(f, label):
    rows = []; ms = [c for c in f if c not in ("ticker", "target_fy", "actual", "n_train")]
    for w, g in {"all": f, "to 2021": f[f.target_fy <= 2021], "from 2022": f[f.target_fy >= 2022]}.items():
        ref = np.sqrt(((g.AR - g.actual) ** 2).mean())
        for m in ms:
            e = g[m] - g.actual; dif = ((e ** 2) - (g.AR - g.actual) ** 2).groupby(g.target_fy).mean()
            t = dif.mean() / (dif.std() / np.sqrt(len(dif))) if m != "AR" and len(dif) > 2 else np.nan
            rows.append(dict(sample=label, window=w, model=m, n=len(g), years=g.target_fy.nunique(), RMSE=np.sqrt((e ** 2).mean()), MAE=e.abs().mean(), RMSE_vs_AR=np.sqrt((e ** 2).mean()) / ref, years_better_than_AR=int((dif < 0).sum()), t_by_year=t))
    return pd.DataFrame(rows)

def decoupling(d):
    """Same-year link between revenue growth and headcount growth, by period, and the gap against the pre-period line."""
    q = d[~d.ticker.isin(WAREHOUSE) & ~d.deal].dropna(subset=["hc", "rev"]).copy(); q["yr"] = q.hc_date.dt.year; rows = []
    P = {"2010-19": (2010, 2019), "2020-21": (2020, 2021), "2022": (2022, 2022), "2023-26": (2023, 2026)}
    for tag, s in {"all firms": q, "firms with 2010-14 data": q[q.ticker.isin(q[q.yr <= 2014].ticker)]}.items():
        a = s[s.yr.between(2010, 2019)]; base = sm.OLS(a.hc, sm.add_constant(a.rev)).fit()
        for k, (lo, hi) in P.items():
            g = s[s.yr.between(lo, hi)]; m = sm.OLS(g.hc, sm.add_constant(g.rev)).fit(cov_type="HC1"); gap = g.hc - (base.params["const"] + base.params["rev"] * g.rev)
            by = gap.groupby(g.yr).median(); fm = gap.groupby(g.ticker).mean(); nv = gap[g.ticker != "NVDA"].mean()
            rows.append(dict(sample=tag, period=k, n=len(g), firms=g.ticker.nunique(), median_revenue_growth=g.rev.median(), median_headcount_growth=g.hc.median(), share_headcount_shrinking=(g.hc < 0).mean(), slope=m.params["rev"], slope_se=m.bse["rev"], intercept=m.params["const"], mean_gap_vs_2010_19_line=gap.mean(), gap_se_firm_means=fm.std() / np.sqrt(len(fm)), median_gap=gap.median(), mean_gap_ex_nvidia=nv, share_firms_below_line=(fm < 0).mean(), median_gap_by_year="; ".join(f"{y}: {v:.1f}" for y, v in by.items())))
    return pd.DataFrame(rows)

def aggregate(d):
    """Sum over the same firms in consecutive years. The four AI-infrastructure builders are shown separately; Amazon is excluded from headcount comparisons."""
    q = d.copy(); q["yr"] = q.hc_date.dt.year; rows = []; raw = pd.read_csv(OUT / "company_annual.csv", parse_dates=["fiscal_year_end"]); cx = raw[raw.metric == "capex"].assign(yr=lambda v: v.fiscal_year_end.dt.year)
    for tag, T in {"builders ex Amazon (MSFT GOOGL META ORCL)": ["MSFT", "GOOGL", "META", "ORCL"], "other 22 firms": [t for t in q.ticker.unique() if t not in ("MSFT", "GOOGL", "META", "ORCL", "AMZN")]}.items():
        for y in range(2011, 2027):
            g = q[q.ticker.isin(T) & (q.yr == y)].dropna(subset=["hc", "rev"]); pr = q[q.ticker.isin(g.ticker) & (q.yr == y - 1)]
            c = lambda yy: cx[cx.ticker.isin(g.ticker) & (cx.yr == yy)].value_usd.sum()
            if len(g): rows.append(dict(group=tag, fiscal_year=y, firms=len(g), employees=g.employees.sum(), headcount_growth_pct=100 * (g.employees.sum() / pr.employees.sum() - 1), revenue_bn=g.revenue.sum() / 1e9, revenue_growth_pct=100 * (g.revenue.sum() / pr.revenue.sum() - 1), capex_bn=c(y) / 1e9))
    return pd.DataFrame(rows)

IND = {"5415 revenue": "QREV5415TUSY", "Software publishers revenue": "REV5112TAXABL144QSA", "Software investment": "B985RC1Q027SBEA", "IT equipment + software investment": "A679RC1Q027SBEA"}

def industry_oos(p, k="CES6054150001", first="2012-01"):
    """4-quarter growth, held only until the next release. Every model is scored on the same origins."""
    rows = []; lag = S[k][6]
    f = features(p, k)
    for n, s in IND.items():
        q = p[s].dropna(); f[n] = (100 * np.log(q / q.shift(4))).reindex(p.index).ffill(limit=2).shift(S[s][6])
    M = {"AR": [], "AR+Rate": ["d_ff"]} | {f"AR+{n}": [n] for n in IND} | {"AR+all industry": list(IND)}
    for h in (3, 6, 12):
        base = p[k].shift(lag); y = 100 * (np.log(p[k].shift(lag - h)) - np.log(base)); d = pd.concat([y.rename("y"), f], axis=1).dropna(subset=["y", "mom12", "mom3", "d_ff"] + list(IND)); out = []
        for t in d.index[d.index >= first]:
            tr = d[d.index <= t - pd.DateOffset(months=h)]
            if len(tr) < 60: continue
            o = dict(origin=t, actual=d.y[t]); o["No change"] = 0.
            for m, c in M.items():
                c = ["mom12", "mom3"] + c; b = np.linalg.lstsq(np.column_stack([np.ones(len(tr)), tr[c]]), tr.y, rcond=None)[0]; o[m] = b[0] + d.loc[t, c].values @ b[1:]
            out.append(o)
        o = pd.DataFrame(out).set_index("origin")
        for w, g in {"all": o, "2012-19": o[:"2019-12"], "2022-26": o["2022-01":]}.items():
            for m in [c for c in o if c != "actual"]:
                e = g[m] - g.actual; a = g.AR - g.actual; t, pv = dm(e, a, h) if m != "AR" else (np.nan, np.nan)
                rows.append(dict(outcome=k, horizon=h, eval=w, first=g.index.min().date(), last=g.index.max().date(), n=len(g), model=m, RMSE=np.sqrt((e ** 2).mean()), RMSE_vs_AR=np.sqrt((e ** 2).mean() / (a ** 2).mean()), DM_t_vs_AR=t, DM_p_vs_AR=pv))
    return pd.DataFrame(rows)

def industry_gap(p):
    """Payroll growth against same-quarter industry revenue growth, before and after 2022."""
    rows = []
    for n in ("5415 revenue", "Software investment"):
        q = p[IND[n]].dropna(); x = 100 * np.log(q / q.shift(4)); y = 100 * np.log(p.CES6054150001.rolling(3).mean().shift(-2) / p.CES6054150001.rolling(3).mean().shift(-2).shift(12))
        d = pd.concat([y.rename("y"), x.rename("x")], axis=1).dropna(); tr = d[:"2019-12"]; m = sm.OLS(tr.y, sm.add_constant(tr.x)).fit()
        for w, g in {"2004-19": tr, "2020-21": d["2020":"2021"], "2022": d["2022":"2022"], "2023-26": d["2023":]}.items():
            rows.append(dict(indicator=n, window=w, quarters=len(g), indicator_growth=g.x.mean(), payroll_growth=g.y.mean(), corr=g.x.corr(g.y) if len(g) > 6 else np.nan, slope_2004_19=m.params["x"], gap_vs_2004_19_line=(g.y - m.params["const"] - m.params["x"] * g.x).mean()))
    return pd.DataFrame(rows)

def main():
    p = load_panel(); d = company_table(p)
    keep = ["ticker", "hc_date", "fy", "employees", "revenue", "hc", "rev", "margin", "d_margin", "rnd", "capex", "d_ff", "deal", "y"]
    T = {"company_panel": d[keep].rename(columns=dict(hc="headcount_growth", rev="revenue_growth", margin="op_margin", d_margin="op_margin_change", rnd="rnd_growth", capex="capex_growth", d_ff="funds_rate_change_12m", deal="deal_year", y="next_year_headcount_growth")),
         "company_regressions": regressions(d), "company_oos": pd.concat([score(company_oos(d), "main"), score(company_oos(d, deals=True), "with deal years")]), "company_decoupling": decoupling(d), "company_aggregate": aggregate(d), "industry_oos": industry_oos(p), "industry_gap": industry_gap(p)}
    pd.set_option("display.width", 230, "display.max_rows", 500, "display.max_columns", 40, "display.max_colwidth", 90)
    for n, t in T.items():
        t.round(3).to_csv(OUT / f"{n}.csv", index=False)
        if n != "company_panel": print("\n==", n); print(t.round(2).to_string())

if __name__ == "__main__":
    main()
