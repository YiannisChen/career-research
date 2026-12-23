"""Cache -> monthly panel, observations.csv, series_dictionary.csv, sep_track_record.csv.

Without the cache, load_panel() rebuilds from the committed observations.csv (Moody's spread is then missing
and the credit models are skipped).
"""
import html, json, os, re
import numpy as np, pandas as pd
from series import OUT, RAW, S

START = "1989-01-01"

def read_fred(s):
    d = pd.read_csv(RAW / f"{s}.csv", na_values=".")
    d.columns = ["date", "value"]
    d["date"] = pd.to_datetime(d["date"])
    return d.dropna().set_index("date")["value"].sort_index()

def indeed():
    a = pd.read_csv(RAW / "aggregate_job_postings_US.csv", parse_dates=["date"])
    a = a[a.variable == "total postings"].set_index("date")["indeed_job_postings_index_SA"]
    b = pd.read_csv(RAW / "job_postings_by_sector_US.csv", parse_dates=["date"])
    b = b[(b.variable == "total postings") & (b.display_name == "Software Development")].set_index("date")["indeed_job_postings_index"]
    # calendar-month mean of the daily index; the last month is partial and is dropped from tests
    return {"ALL_POSTINGS": a.resample("MS").mean(), "SWE_POSTINGS": b.resample("MS").mean()}, b.index.max()

def raw_series():
    out = {s: read_fred(s) for s in S if not s.endswith("POSTINGS")}
    n = out["NASDAQCOM"]; out["NASDAQCOM"] = n.resample("MS").mean().iloc[:None if n.index[-1].day >= 25 else -1]     # drop the partial month
    ind, last = indeed()
    out.update(ind)
    if last.day < 25:                       # incomplete month
        for k in ind: out[k] = out[k].iloc[:-1]
    return out

def write_tables(raw):
    ret = json.loads((RAW / "retrieved.json").read_text())["date"]
    rows, dic = [], []
    for s, x in raw.items():
        concept, unit, freq, sa, pop, tr, lag, store, note = S[s]
        x = x[x.index >= START]
        dic.append(dict(series_id=s, concept=concept, unit=unit, frequency=freq, seasonal_adjustment=sa, population=pop, geography="US",
                        start=x.index.min().date(), end=x.index.max().date(), n=len(x), transformation=tr, publication_lag_months=lag,
                        source_id=("INDEED" if s.endswith("POSTINGS") else "FRED-" + s), stored_in_repo=store, break_notes=note))
        if not store: continue
        if s.startswith("DFEDTAR"): x = x[x.diff().fillna(1) != 0]     # keep only change dates
        rows += [(s, d.date(), round(float(v), 5), unit, "Unknown", ret, ("INDEED" if s.endswith("POSTINGS") else "FRED-" + s)) for d, v in x.items()]
    pd.DataFrame(rows, columns=["series_id", "observation_period", "value", "unit", "published_at", "vintage_date", "source_id"]).to_csv(OUT / "observations.csv", index=False)
    pd.DataFrame(dic).to_csv(OUT / "series_dictionary.csv", index=False)

def load_series():
    if (RAW / "retrieved.json").exists() and not os.environ.get("CYCLE_OFFLINE"): return raw_series()
    o = pd.read_csv(OUT / "observations.csv", parse_dates=["observation_period"])
    return {k: g.set_index("observation_period")["value"].sort_index() for k, g in o.groupby("series_id")}

def load_panel(raw=None):
    """Monthly panel. Quarterly series stay NaN outside their own quarter-start month (no interpolation)."""
    raw = raw or load_series()
    return pd.DataFrame({k: v for k, v in raw.items() if not k.startswith("DFEDTAR")}).loc[START:].asfreq("MS")

def sep_track(ff):
    """December SEP medians for the year-end funds rate vs the realised year-end target midpoint."""
    hi = read_fred("DFEDTARU")
    rows = []
    for f in sorted((RAW / "sep").glob("*12??.htm")):
        t = f.read_text(errors="ignore"); y0 = int(f.stem[:4])
        i = t.find("<table"); tab = t[i:t.find("</table>", i)]
        R = [[re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", "", c))).strip() for c in re.findall(r"<t[hd].*?</t[hd]>", r, re.S)] for r in re.findall(r"<tr.*?</tr>", tab, re.S)]
        yrs = next((r[1:] if r[0] == "Variable" else r for r in R if len(r) > 3 and any(re.fullmatch(r"20\d\d", c) for c in r[:2])), None)
        ffr = next((r for r in R if r and r[0].lower().startswith("federal funds rate")), None)
        if not yrs or not ffr: rows.append(dict(sep=f.stem, target_year=None, note="no median table")); continue
        k = yrs.index("Longer run")
        for y, v in zip(yrs[:k], ffr[1:1 + k]):
            y = int(y); h = y - y0
            if h == 0: continue
            real = hi[:f"{y}-12-31"].iloc[-1] - 0.125 if y <= hi.index.max().year else np.nan
            rows.append(dict(sep=f.stem, target_year=y, horizon_years=h, sep_median=float(v), realised_midpoint=real))
    d = pd.DataFrame(rows); d["error_pp"] = d.realised_midpoint - d.sep_median
    d.to_csv(OUT / "sep_track_record.csv", index=False)
    g = d.dropna(subset=["error_pp"]).groupby("horizon_years").error_pp
    print("SEP funds-rate errors (realised - median):\n", g.agg(n="count", mean="mean", mae=lambda e: e.abs().mean(), worst=lambda e: e.abs().max()).round(2))

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    raw = raw_series(); write_tables(raw); sep_track(raw["FEDFUNDS"])
    p = load_panel(raw); print(p.shape, p.index.min().date(), p.index.max().date()); print(p.tail(3).T.to_string())
