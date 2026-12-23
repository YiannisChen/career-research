"""Run: python3 -I is not needed; plain `python3 test_cycle.py`. Fails loudly on any broken assumption."""
import numpy as np, pandas as pd
import backtest as b
from build_panel import load_panel
from series import OUT, S

def test_lag_sign():
    """Outcome built to follow the predictor by exactly 9 months must peak at h=+9."""
    rng = np.random.default_rng(1); i = pd.date_range("1990-01-01", periods=420, freq="MS")
    x = pd.Series(rng.normal(size=420), i); y = x.shift(9) + rng.normal(scale=.3, size=420)
    r = {h: b.hac_corr(x, y.shift(-h), 3)[0] for h in b.H}
    assert max(r, key=r.get) == 9, r

def test_no_leakage(p):
    """Corrupting everything after an origin must not move any forecast made up to that origin."""
    cut = pd.Timestamp("2018-06-01"); q = p.astype(float); q.loc[q.index > cut] *= 3.7
    for k in ("CES6054150001", "JTS540099HIR"):
        a, c = b.oos(p, k, 6), b.oos(q, k, 6); m = [x for x in a if x not in ("actual",)]
        pd.testing.assert_frame_equal(a.loc[:cut, m], c.loc[:cut, m])
    # and the unpublished current month must not matter either
    q = p.astype(float); q.loc[cut, "CES6054150001"] *= 2
    a, c = b.oos(p, "CES6054150001", 6), b.oos(q, "CES6054150001", 6)
    pd.testing.assert_series_equal(a.loc[cut, ["AR", "AR+Rate"]], c.loc[cut, ["AR", "AR+Rate"]])

def test_hand_values(p):
    """Three points per key series, typed from the FRED series pages / files, and transformations recomputed by hand."""
    for s, d, v in [("FEDFUNDS", "2026-11-01", 3.88), ("FEDFUNDS", "2026-09-01", 3.75), ("FEDFUNDS", "2026-07-01", 3.63),
                    ("CES6054150001", "1990-01-01", 409.5), ("CES6054150001", "2022-11-01", 2482.9), ("CES6054150001", "2026-11-01", 2351.1)]:
        assert abs(p.loc[d, s] - v) < 1e-6, (s, d)
    y = b.outc(p, "CES6054150001"); assert abs(y["2026-11-01"] - 100 * np.log(2351.1 / 2381.5)) < 1e-6
    assert abs(b.pred(p, "FEDFUNDS")["2026-11-01"] - (3.88 - p.loc["2025-11-01", "FEDFUNDS"])) < 1e-9

def test_files():
    o = pd.read_csv(OUT / "observations.csv")
    assert not o.duplicated(["series_id", "observation_period"]).any()
    assert not (o[o.unit.isin(["thousand jobs", "2020-02-01 = 100"])].value <= 0).any()
    assert "BAA10YM" not in set(o.series_id)
    assert set(o.series_id) == {k for k, v in S.items() if v[7]}
    for _, g in o.groupby("series_id"): assert g.observation_period.is_monotonic_increasing
    m = pd.read_csv(OUT / "source_manifest.csv"); assert m.source_id.is_unique
    for f in ("series_dictionary", "forecasts", "cohort_inputs"):
        t = pd.read_csv(OUT / f"{f}.csv"); assert set(t.source_id) <= set(m.source_id), (f, set(t.source_id) - set(m.source_id))
    f = pd.read_csv(OUT / "forecasts.csv"); assert f.forecast_id.is_unique
    sc = pd.read_csv(OUT / "signal_cards.csv"); ids = {x for c in sc.source_ids for x in c.split("; ")}; assert ids <= set(m.source_id), ids - set(m.source_id)

if __name__ == "__main__":
    p = load_panel()
    test_lag_sign(); print("ok lag sign"); test_no_leakage(p); print("ok no leakage"); test_hand_values(p); print("ok hand values"); test_files(); print("ok files")
