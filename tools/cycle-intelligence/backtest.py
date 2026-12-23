"""Lead-lag grid, event windows, out-of-sample forecasts, structural-break and signal-rule checks.

Conventions
- x_t = predictor change over the 12 months ending in t (levels for spreads / lending standards).
- y_{t+h} = outcome change over the 12 months ending in t+h. h>0: predictor leads. h<0: placebo (outcome leads).
- Latest-vintage data except realtime(): results are pseudo-out-of-sample, not real-time.
"""
import os, tempfile, warnings
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy import stats
from build_panel import load_panel, load_series
from series import OUT, RAW, S

warnings.filterwarnings("ignore")
H = [-24, -18, -12, -9, -6, -3, 0, 3, 6, 9, 12, 18, 24]
REG = {"full": (None, None), "1990-2011": (None, "2011-12"), "2012-19": ("2012-01", "2019-12"), "2020-21": ("2020-01", "2021-12"),
       "2022-26": ("2022-01", None), "full ex 2020-21": ("ex", None)}
LEVEL = {"BAA10YM", "DRTSCILM"}
LOGS = {k for k, v in S.items() if v[5] == "log change"}

def pred(p, k): return p[k] if k in LEVEL else p[k] - p[k].shift(12)
def outc(p, k, m=12): return 100 * (np.log(p[k]) - np.log(p[k].shift(m))) if k in LOGS else p[k] - p[k].shift(m)

def window(d, reg):
    a, b = REG[reg]
    if a == "ex": return d[(d.index < "2020-01-01") | (d.index > "2021-12-31")]
    return d.loc[a:b]

def hac_corr(x, y, lags):
    """Correlation with a HAC interval from the standardised regression. Returns r, lo, hi, n."""
    d = pd.concat([x, y], axis=1).dropna(); n = len(d)
    if n < 24 or d.iloc[:, 0].std() == 0 or d.iloc[:, 1].std() == 0: return (np.nan,) * 3 + (n,)
    z = (d - d.mean()) / d.std()
    m = sm.OLS(z.iloc[:, 1], sm.add_constant(z.iloc[:, 0])).fit(cov_type="HAC", cov_kwds={"maxlags": min(lags, n // 3), "use_correction": True})
    r, se = m.params.iloc[1], m.bse.iloc[1]; c = stats.t.ppf(.975, max(n // 12, 2))   # df = non-overlapping years, deliberately conservative
    return r, r - c * se, r + c * se, n

def shift_p(x, y, hs, rng, n=400):
    """Family-wise p-value: how often does a randomly rotated predictor reach this max |r| over the positive horizons?"""
    d = pd.concat([x.rename("x")] + [y.shift(-h).rename(h) for h in hs], axis=1).dropna()
    if len(d) < 60: return np.nan
    X = d.x.values; Y = d[hs].values; Y = (Y - Y.mean(0)) / Y.std(0)
    f = lambda v: np.abs(((v - v.mean()) / v.std()) @ Y / len(v)).max()
    o = f(X); k = rng.integers(12, len(X) - 12, n)
    return (1 + sum(f(np.roll(X, i)) >= o for i in k)) / (n + 1)

def lag_grid(p):
    preds = [k for k in ("FEDFUNDS", "GS2", "BAA10YM", "DRTSCILM") if k in p]
    with ProcessPoolExecutor(4) as ex: return pd.concat(ex.map(_lag_one, [p] * len(preds), preds), ignore_index=True)

def _lag_one(p, a):
    outs = ["CES6054150001", "USINFO", "JTS540099HIR", "JTU5100HIR", "CGBD2024", "SWE_POSTINGS", "PAYEMS", "JTSHIR", "USCONS"]
    rng = np.random.default_rng(0); rows = []
    for a in (a,):
        for b in outs:
            x, y = pred(p, a), outc(p, b)
            for reg in REG:
                for h in H:
                    q = window(pd.concat([x.rename("x"), y.shift(-h).rename("y")], axis=1).loc[lambda d: d.index <= p.index.max()], reg)
                    r, lo, hi, n = hac_corr(q.x, q.y, 18 if a != "DRTSCILM" else 6)
                    e = q.dropna()
                    rows.append(dict(predictor=a, outcome=b, regime=reg, horizon=h, period_start=e.index.min(), period_end=e.index.max(), n=n, r=r, lo=lo, hi=hi,
                                     fw_p=np.nan))
                if reg == "full" and a != "DRTSCILM":
                    pv = shift_p(x, y, [h for h in H if h >= 0], rng)
                    for q in rows[-len(H):]: q["fw_p"] = pv
    return pd.DataFrame(rows)

def events(p, raw):
    """Cycle turning points derived from the target-rate series, not typed in by hand."""
    t = pd.concat([raw["DFEDTAR"]["1993":], raw["DFEDTARU"]]); c = t.diff(); c = c[(c != 0) & c.notna()]
    c = c[c.index != "2008-12-16"]                       # switch from a single target to a range: same easing cycle
    sg = np.sign(c); rows = []
    for i in range(len(c)):
        if i == 0: continue
        gap = (c.index[i] - c.index[i - 1]).days
        if sg.iloc[i] != sg.iloc[i - 1] or gap > 540:
            rows.append((c.index[i], "first cut" if sg.iloc[i] < 0 else "first hike"))
            if sg.iloc[i] < 0 and sg.iloc[i - 1] > 0: rows.append((c.index[i - 1], "last hike"))
    ev = pd.DataFrame(rows, columns=["date", "event"]).sort_values("date").reset_index(drop=True)
    out = []; last = p.CES6054150001.dropna().index.max()
    for _, e in ev.iterrows():
        m = e.date.to_period("M").to_timestamp()
        rec = p.USREC[m: m + pd.DateOffset(months=12)].max()
        for k in ("CES6054150001", "USINFO", "PAYEMS", "SWE_POSTINGS"):
            b = p[k].get(m, np.nan)
            d = dict(event=e.event, date=e.date.date(), series=k, recession_within_12m=bool(rec), prior_12m=100 * np.log(b / p[k].get(m - pd.DateOffset(months=12), np.nan)))
            for h in (6, 12, 18, 24):
                w = m + pd.DateOffset(months=h)
                d[f"next_{h}m"] = 100 * np.log(p[k].get(w, np.nan) / b) if w <= last else np.nan
            out.append(d)
        for k in ("JTS540099HIR", "CGBD2024"):
            s = p[k].rolling(3, center=True).mean() if k.startswith("JTS") else p[k].rolling(12).mean()
            b = s.get(m, np.nan)
            d = dict(event=e.event, date=e.date.date(), series=k + (" (3m avg)" if k.startswith("JTS") else " (12m avg)"), recession_within_12m=bool(rec), prior_12m=b - s.get(m - pd.DateOffset(months=12), np.nan))
            for h in (6, 12, 18, 24): d[f"next_{h}m"] = s.get(m + pd.DateOffset(months=h), np.nan) - b
            out.append(d)
    return pd.DataFrame(out)

# ---------- out-of-sample ----------
def features(p, k):
    """Everything is shifted by its publication lag, so row t is what was observable at the end of month t."""
    L = lambda s: S[s][6]
    f = pd.DataFrame(index=p.index); lag = L(k)
    dy = outc(p, k, 1) if k in LOGS else None
    f["mom12"] = outc(p, k, 12).shift(lag)
    if k in LOGS: f["mom3"] = outc(p, k, 3).shift(lag)
    f["d_ff"] = pred(p, "FEDFUNDS").shift(L("FEDFUNDS"))
    f["d_gs2"] = pred(p, "GS2").shift(L("GS2"))
    if "BAA10YM" in p: f["baa"] = p.BAA10YM.shift(L("BAA10YM"))
    f["sloos"] = p.DRTSCILM.ffill(limit=2).shift(L("DRTSCILM"))      # last survey already released; held for its own quarter only
    f["d_u"] = pred(p, "UNRATE").shift(L("UNRATE"))
    f["infl"] = (100 * np.log(p.PCEPILFE / p.PCEPILFE.shift(12))).shift(L("PCEPILFE"))
    return f

MODELS = {"AR": ["mom12", "mom3"], "Rate": ["d_ff"], "AR+Rate": ["mom12", "mom3", "d_ff"], "AR+2y": ["mom12", "mom3", "d_gs2"],
          "AR+Credit": ["mom12", "mom3", "baa"], "AR+SLOOS": ["mom12", "mom3", "sloos"], "AR+Rate+Credit+Growth": ["mom12", "mom3", "d_ff", "baa", "d_u", "infl"]}

def oos(p, k, h, first_eval="2012-01", min_train=60):
    lag = S[k][6]; f = features(p, k)
    base = p[k].shift(lag)                                  # last published value at origin t
    fut = p[k].shift(lag - h)                               # value h months after that last published observation
    y = 100 * (np.log(fut) - np.log(base)) if k in LOGS else fut - base
    rows = []
    mods = {m: [c for c in v if c in f] for m, v in MODELS.items() if all(c in f or c == "mom3" for c in v)}
    for t in p.index[p.index >= first_eval]:
        if np.isnan(y.get(t, np.nan)): continue
        tr = y.index[y.index <= t - pd.DateOffset(months=h)]          # only targets already realised AND published at t
        yt = y[tr].dropna()
        if len(yt) < min_train: continue
        r = dict(origin=t, actual=y[t], n_train=len(yt)); r["No change"] = 0.0; r["Historical mean"] = yt.mean()
        if k in LOGS: r["Momentum"] = f.mom12[t] * h / 12
        for m, c in mods.items():
            d = pd.concat([y[tr], f.loc[tr, c]], axis=1).dropna()
            if len(d) < min_train or f.loc[t, c].isna().any(): continue
            A = np.column_stack([np.ones(len(d)), d[c].values]); b = np.linalg.lstsq(A, d.iloc[:, 0].values, rcond=None)[0]
            r[m] = b[0] + f.loc[t, c].values @ b[1:]
        rows.append(r)
    return pd.DataFrame(rows).set_index("origin") if rows else pd.DataFrame()

def dm(e1, e2, h):
    """Diebold-Mariano on squared error, Newey-West with h lags, Harvey small-sample correction. Negative = model 1 better."""
    d = (e1 ** 2 - e2 ** 2).dropna(); n = len(d)
    if n < 24 or d.std() == 0: return np.nan, np.nan
    m = sm.OLS(d.values, np.ones(n)).fit(cov_type="HAC", cov_kwds={"maxlags": h})
    c = np.sqrt(max((n + 1 - 2 * h + h * (h - 1) / n) / n, .05)); t = m.tvalues[0] * c
    return t, 2 * stats.t.sf(abs(t), n - 1)

def oos_table(p):
    rows, keep = [], {}
    plan = [(k, h, "2012-01", 60) for k in ("CES6054150001", "USINFO", "PAYEMS", "JTS540099HIR", "CGBD2024") for h in (3, 6, 12)]
    plan += [("SWE_POSTINGS", h, "2023-01", 18) for h in (3, 6)]
    for k, h, a, mt in plan:
        if k == "CGBD2024" and h != 12: continue            # NSA: only 12-month changes are free of seasonality
        f = oos(p, k, h, a, mt)
        if f.empty: continue
        f = f.dropna(); keep[(k, h)] = f
        for reg, (lo, hi) in {"all": (a, None), "2012-19": ("2012", "2019"), "2020-21": ("2020", "2021"), "2022-26": ("2022", None)}.items():
            g = f.loc[lo:hi]
            if len(g) < 12: continue
            ref = "AR" if "AR" in g else "Historical mean"
            for m in [c for c in g if c not in ("actual", "n_train")]:
                e = g[m] - g.actual; t, pv = dm(e, g[ref] - g.actual, h) if m != ref else (np.nan, np.nan)
                rows.append(dict(outcome=k, horizon=h, eval=reg, first=g.index.min().date(), last=g.index.max().date(), n=len(g), independent_windows=len(g) // h, model=m,
                                 MAE=e.abs().mean(), RMSE=np.sqrt((e ** 2).mean()), direction_acc=(np.sign(g[m]) == np.sign(g.actual)).mean() if m != "No change" else np.nan,
                                 always_up_acc=(g.actual > 0).mean(), RMSE_vs_AR=np.sqrt((e ** 2).mean()) / np.sqrt(((g[ref] - g.actual) ** 2).mean()), DM_t_vs_AR=t, DM_p_vs_AR=pv))
    return pd.DataFrame(rows), keep

# ---------- structural break ----------
def breaks(p):
    """Fit y(12m ahead) on momentum + rate change (+spread) before a cutoff, then score the later period with frozen coefficients."""
    rows, paths = [], {}
    for k in ("CES6054150001", "USINFO", "CES5051800001", "CES6054120001", "CES6054130001", "CES6054160001", "USCONS", "PAYEMS"):
        y = outc(p, k, 12); X = pd.DataFrame({"mom": y.shift(12), "d_ff": pred(p, "FEDFUNDS").shift(12)})
        if "BAA10YM" in p: X["baa"] = p.BAA10YM.shift(12)
        d = pd.concat([y.rename("y"), X], axis=1).dropna()
        for cut, start in (("2019-12", "1991"), ("2022-11", "1991"), ("2019-12", "2003"), ("2022-11", "2003")):
            tr = d[start:cut]; tr = tr[(tr.index < "2020-01-01") | (tr.index > "2021-12-31")] if cut == "2022-11" else tr
            te = d["2023-11":]                                # first full 12-month window after Nov 2022
            m = sm.OLS(tr.y, sm.add_constant(tr.drop(columns="y"))).fit()
            f = m.predict(sm.add_constant(te.drop(columns="y"), has_constant="add")); e = te.y - f
            rows.append(dict(series=k, trained_from=start, trained_to=cut, n_train=len(tr), in_sample_rmse=np.sqrt(m.mse_resid), test_first=te.index.min().date(), test_last=te.index.max().date(), n_test=len(te),
                             mean_actual=te.y.mean(), mean_predicted=f.mean(), mean_gap=e.mean(), gap_in_sd=e.mean() / np.sqrt(m.mse_resid)))
            paths[(k, start, cut)] = pd.DataFrame({"actual": te.y, "pred": f})
    # interaction test on the rate coefficient
    co = []
    for k in ("CES6054150001", "USINFO", "PAYEMS", "USCONS", "JTS540099HIR"):
        for h in (6, 12, 18):
            y = outc(p, k, 12).shift(-h); x = pred(p, "FEDFUNDS"); post = pd.Series((p.index >= "2022-11-01").astype(float), p.index)
            pan = pd.Series(((p.index >= "2020-01-01") & (p.index <= "2021-12-31")).astype(float), p.index)
            d = pd.DataFrame({"y": y, "x": x, "post": post, "x_post": x * post, "pan": pan, "x_pan": x * pan}).dropna()
            m = sm.OLS(d.y, sm.add_constant(d.drop(columns="y"))).fit(cov_type="HAC", cov_kwds={"maxlags": 18, "use_correction": True})
            co.append(dict(outcome=k, horizon=h, n=len(d), n_post=int(d.post.sum()), b_pre=m.params["x"], se_pre=m.bse["x"], b_post_minus_pre=m.params["x_post"], se_diff=m.bse["x_post"], p_diff=m.pvalues["x_post"]))
    return pd.DataFrame(rows), pd.DataFrame(co)

# ---------- real-time check with ALFRED vintages ----------
def realtime(p):
    """Re-run AR vs AR+Rate at quarterly origins on the payroll history as published then, against the same origins on today's data."""
    files = sorted((RAW / "vintages").glob("*.csv")); k = "CES6054150001"; ff = pred(p, "FEDFUNDS"); rows = []
    for f in files:
        v = pd.read_csv(f, na_values="."); v.columns = ["d", "v"]; v = v.assign(d=pd.to_datetime(v.d)).dropna().set_index("d").v
        base = v.index.max(); t = pd.Timestamp(f.stem).to_period("M").to_timestamp()
        for h in (6, 12):
            tgt = base + pd.DateOffset(months=h)
            if tgt > p[k].dropna().index.max(): continue
            act = 100 * np.log(p[k][tgt] / p[k][base]); r = dict(origin=t, horizon=h, actual=act)
            for name, s in (("vintage", v), ("latest", p[k].dropna()[:base])):
                L = 100 * np.log(s); d = pd.DataFrame({"y": L.shift(-h) - L, "m12": L - L.shift(12), "m3": L - L.shift(3), "ff": ff.reindex(L.index)})
                tr = d.dropna()
                for m, c in (("AR", ["m12", "m3"]), ("AR+Rate", ["m12", "m3", "ff"])):
                    b = np.linalg.lstsq(np.column_stack([np.ones(len(tr)), tr[c]]), tr.y, rcond=None)[0]
                    r[f"{m} {name}"] = b[0] + d.loc[base, c].values @ b[1:]
            r["No change"] = 0.0; rows.append(r)
    d = pd.DataFrame(rows); out = []
    for h, g in d.groupby("horizon"):
        for m in [c for c in g if c not in ("origin", "horizon", "actual")]:
            e = g[m] - g.actual; out.append(dict(horizon=h, model=m, n=len(g), first=g.origin.min().date(), last=g.origin.max().date(), MAE=e.abs().mean(), RMSE=np.sqrt((e ** 2).mean()), direction_acc=(np.sign(g[m]) == np.sign(g.actual)).mean() if m != "No change" else np.nan))
    return pd.DataFrame(out)

# ---------- do the provisional trigger rules work historically? ----------
def rules(p):
    """Rule fires at t using data published by t. Success = computer systems design payrolls are higher 12 months later."""
    k = "CES6054150001"; g3 = outc(p, k, 3).shift(1); fut = outc(p, k, 12).shift(-12); ff = pred(p, "FEDFUNDS").shift(1)
    hr = (p.JTS540099HIR.rolling(3).mean() - p.JTS540099HIR.rolling(3).mean().shift(12)).shift(2)
    R = {"payroll 3m growth >0, two quarters running": (g3 > 0) & (g3.shift(3) > 0), "funds rate lower than 12m ago": ff < -.10, "funds rate higher than 12m ago": ff > .10,
         "PBS hires rate up YoY, two quarters running": (hr > 0) & (hr.shift(3) > 0)}
    if "BAA10YM" in p: R["Baa spread below its 12m average"] = (p.BAA10YM < p.BAA10YM.rolling(12).mean()).shift(1) == True
    rows = []
    for win, (a, b) in {"1991-2025": ("1991-06", None), "ex 2020-21": ("ex", None), "2012-25": ("2012-01", None), "2022-25": ("2022-01", None)}.items():
        for n, s in R.items():
            start = "2002-04-01" if "hires" in n else "1991-06-01"
            d = pd.DataFrame({"s": s, "f": fut})[start:].dropna()
            d = d[(d.index < "2020-01-01") | (d.index > "2021-12-31")] if a == "ex" else d[a:b]
            if len(d) < 12: continue
            on, off = d[d.s], d[~d.s]
            rows.append(dict(rule=n, window=win, n=len(d), n_on=len(on), growth_after_on=on.f.mean(), growth_after_off=off.f.mean(), share_positive_on=(on.f > 0).mean() if len(on) else np.nan,
                             base_rate_positive=(d.f > 0).mean(), missed=((d.f > 0) & ~d.s).sum() / max((d.f > 0).sum(), 1)))
    return pd.DataFrame(rows)

def main():
    global OUT
    if os.environ.get('CYCLE_OFFLINE'): OUT = Path(tempfile.mkdtemp(prefix='cycle-offline-')); print('offline run, results in', OUT)
    raw = load_series(); p = load_panel(raw)
    lg = lag_grid(p); ev = events(p, raw); oo, _ = oos_table(p); br, co = breaks(p); ru = rules(p); rt = realtime(p) if (RAW / 'vintages').exists() and not os.environ.get('CYCLE_OFFLINE') else None
    if rt is not None: rt.round(3).to_csv(OUT / 'realtime_check.csv', index=False)
    tsd = pd.DataFrame(dict(predictor=lg.predictor, outcome=lg.outcome, change_definition=["level" if a in LEVEL else "12m change" for a in lg.predictor], horizon=lg.horizon,
        period_start=lg.period_start.dt.date, period_end=lg.period_end.dt.date, regime=lg.regime, n=lg.n, effect_estimate=lg.r.round(3), CI_low=lg.lo.round(3), CI_high=lg.hi.round(3), fw_p=lg.fw_p.round(3),
        OOS_baseline_metric="see oos_results.csv", OOS_model_metric="see oos_results.csv", test_config="Pearson r, Newey-West 18m, t df=n/12",
        limitation=["overlapping 12m changes; latest vintage; exploratory"] * len(lg)))
    for n, d in (("lag_results", tsd), ("event_results", ev), ("oos_results", oo), ("break_frozen_model", br), ("break_rate_coefficient", co), ("signal_rule_check", ru)):
        d.round(3).to_csv(OUT / f"{n}.csv", index=False)
    pd.set_option("display.width", 220, "display.max_rows", 500, "display.max_columns", 40)
    t = lg[(lg.regime.isin(["full", "2012-19", "2022-26", "full ex 2020-21"])) & (lg.predictor.isin(["FEDFUNDS", "BAA10YM", "GS2"])) & lg.outcome.isin(["CES6054150001", "JTS540099HIR", "CGBD2024", "SWE_POSTINGS", "PAYEMS"])]
    print(t.pivot_table(index=["predictor", "outcome", "regime"], columns="horizon", values="r").round(2).to_string())
    print(lg[lg.regime == "full"].drop_duplicates(["predictor", "outcome"])[["predictor", "outcome", "n", "fw_p"]].round(3).to_string())
    print(ev.round(1).to_string()); print(oo[oo["eval"].isin(["all", "2022-26"])].drop(columns=["first", "last"]).round(2).to_string()); print(br.round(2).to_string()); print(co.round(2).to_string()); print(ru.round(2).to_string())
    if rt is not None: print(rt.round(2).to_string())

if __name__ == "__main__":
    main()
