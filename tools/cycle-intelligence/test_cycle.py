"""Run: python3 -I is not needed; plain `python3 test_cycle.py`. Fails loudly on any broken assumption."""
import numpy as np, pandas as pd
import backtest as b
import company_panel as c
import cost_model as m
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
    man = pd.read_csv(OUT / "source_manifest.csv"); assert man.source_id.is_unique
    for f in ("series_dictionary", "forecasts", "cohort_inputs", "company_headcount"):
        t = pd.read_csv(OUT / f"{f}.csv"); assert set(t.source_id) <= set(man.source_id), (f, set(t.source_id) - set(man.source_id))
    for x in pd.read_csv(OUT / "cost_inputs.csv").source_id: assert set(x.split("; ")) <= set(man.source_id) | {"ASSUMPTION", "JOURNAL"}, x
    f = pd.read_csv(OUT / "forecasts.csv"); assert f.forecast_id.is_unique
    sc = pd.read_csv(OUT / "signal_cards.csv"); ids = {x for c in sc.source_ids for x in c.split("; ")}; assert ids <= set(man.source_id), ids - set(man.source_id)

def test_company(p):
    """Typed from the filings: revenue in the 10-K, headcount in the 10-K text. Then no future data in the company forecasts."""
    a = pd.read_csv(OUT / "company_annual.csv"); h = pd.read_csv(OUT / "company_headcount.csv"); v = lambda t, d, k: a[(a.ticker == t) & (a.fiscal_year_end == d) & (a.metric == k)].value_usd.iloc[0]
    assert not a.duplicated(["ticker", "fiscal_year_end", "metric"]).any() and not h.duplicated(["ticker", "fiscal_year_end"]).any() and (h.employees > 0).all()
    assert round(v("MSFT", "2026-06-30", "revenue") / 1e9, 2) == 331.84 and round(v("META", "2025-12-31", "revenue") / 1e9, 2) == 200.97
    for t, d, n in (("MSFT", "2026-06-30", 223000), ("ORCL", "2026-05-31", 141000), ("META", "2025-12-31", 78865), ("CRM", "2025-01-31", 76453)): assert h[(h.ticker == t) & (h.fiscal_year_end == d)].employees.iloc[0] == n
    d = c.company_table(p); r = d[(d.ticker == "MSFT") & (d.fy == 2026)].iloc[0]; assert abs(r.hc - 100 * np.log(223000 / 228000)) < 1e-9
    assert (d.y_date.dropna() > d.hc_date[d.y_date.notna()]).all()
    f = c.company_oos(d); q = d.copy(); late = q.y_date > "2021-12-31"; q.loc[late, "y"] = q.loc[late, "y"] * -9        # corrupt later outcomes only
    g = c.company_oos(q); k = [x for x in f if x != "actual"]; pd.testing.assert_frame_equal(f[f.target_fy <= 2022][k], g[g.target_fy <= 2022][k])

def test_cost():
    """Outlay recomputed by hand, taxes at bracket edges, and the sign of each lever."""
    s = m.summary(m.BASE); tuition = 32 * 1922 * .75; months = 28
    hand = tuition * 1.0025 + 450 + 5000 + 3049 * months / 12 + 3 * 225 + 3 * 1004 + months * 3037 - m.us_net(38 * 40 * 12, 2028) - m.us_net(38 * 40 * 26, 2029)
    assert abs(s["net_outlay_to_graduation"] - hand) < 1, (s, hand)
    assert abs(m.bracket(50400, m.FED) - (1240 + 4560)) < 1e-6 and m.bracket(-5, m.FED) == 0
    n = lambda **k: m.summary(m.BASE | k)["npv"]
    assert n(us_salary=1.4e5) > n() > n(scholarship=0.) and n(cn_salary=2e5) < n() and n(opt_fee_initial=7e4) < n()
    x = m.breakeven_salary(m.BASE); assert abs(n(us_salary=x)) < 1

def test_phase2():
    """Turning-point dating on a made-up series, the date-window parser on real phrasings, the verdict rule, and consistency of the committed tables."""
    import eligibility as e, supply_segments as u, transmission as t
    i = pd.date_range("2000-01-01", periods=60, freq="MS"); x = pd.Series(np.abs(np.arange(60) - 30.), i)
    assert t.turn(x, "2001-01", "2004-06", "trough") == i[30] and t.turn(x, "2001-01", "2004-06", "peak") is None                 # a max on the window edge is not a turn
    m = lambda y, k: y * 12 + k
    assert e.window("graduating between Fall 2027 & Summer 2028", True) == (m(2027, 9), m(2028, 9))
    assert e.window("a graduation date expected in or after December 2027", True) == (m(2027, 12), None)
    assert e.window("Must graduate before Summer 2028.", True) == (None, m(2028, 5)) and e.window("graduating by June 2028", True) == (None, m(2028, 6))
    assert e.window("December 2027", False) is None                                                                              # one date without its sentence stays Unknown
    assert e.window("with a graduate date in early to mid 2028", True) == (m(2028, 1), m(2028, 8))
    r = lambda **k: pd.Series(dict(level="Intern", degree="Pass", grad_S1="Pass", work_auth="Pass", cpt_timing="Pass（需学校批准）") | k)
    assert e.verdict(r(), "S1") == "confirmed eligible" and e.verdict(r(work_auth="Unknown"), "S1") == "Unknown" and e.verdict(r(work_auth="Unknown", degree="Fail"), "S1") == "confirmed ineligible"
    d = pd.read_csv(OUT / "eligibility.csv"); assert not d.duplicated(["company", "title", "level", "url"]).any()
    for s in ("S1", "S2"): assert ((d["verdict_" + s] != "confirmed eligible") | (d.degree.eq("Pass") & d["grad_" + s].eq("Pass") & d.work_auth.eq("Pass"))).all()
    q = u.run(); z = q[(q.scenario == "base") & (q.weights == "base") & (q.intl_share == "base") & (q.year == "2022/23")].set_index("segment").thousand
    assert abs(z["A+B+C 合计"] - (77.223 + 114.078)) < 1e-6
    man = set(pd.read_csv(OUT / "source_manifest.csv").source_id)
    for f in ("vc_annual", "nace_projections", "leading_indicators"): assert {a for c in pd.read_csv(OUT / f"{f}.csv")["source_ids" if f == "leading_indicators" else "source_id"] for a in c.split("; ")} <= man, f

def test_us_geo():
    """Real strings from the boards. The first version of the filter read CA as California in "Toronto, ON, CA" and "or" as Oregon."""
    from us_geo import is_us, us_posting
    for x in ("Toronto, ON, CA", "Toronto, CA", "CA-Ontario-Toronto", "CA-Quebec-Remote", "Canada - Remote (ON, AB, BC, or NS Only)", "Tel Aviv - IL", "Tel Aviv, IL", "IL-Tel Aviv-MSO", "CO-Colombia-Remote", "London or Dublin", "Sydney or Melbourne",
              "Pune or Bangalore, India", "Poland OR Romania", "Dublin, Ireland", "Remote", "Remote in Canada", "In-Office", ""): assert not is_us(x), x
    for x in ("San Francisco, CA", "US-CA-Dublin", "Dublin, CA", "Dublin, OH", "Vancouver, WA", "Melbourne, FL", "Remote in USA", "SF or Remote (US/Canada)", "Toronto, ON, CA; Seattle, WA, US", "West Lafayette, Indiana", "Georgia - Atlanta", "Honolulu, HI",
              "Toronto, Seattle, San Francisco, New York", ["Montreal, QC, Canada", "Austin, TX"]): assert is_us(x), x
    assert not us_posting("Forward Deployed Software Engineer, Internship - France", "New York, NY") and us_posting("Software Engineer Intern (2027) - Austin, TX", "In-Office") and not us_posting("Software Engineer Intern (2027) - London, UK", "In-Office")
    d = pd.read_csv(OUT / "eligibility.csv"); assert not d.title.str.contains("Toronto|Canada|London|France|Tel Aviv").any() and set(d.us_location) == {"已写明", "地点未写"}

if __name__ == "__main__":
    p = load_panel()
    test_lag_sign(); print("ok lag sign"); test_no_leakage(p); print("ok no leakage"); test_hand_values(p); print("ok hand values"); test_files(); print("ok files"); test_company(p); print("ok company panel"); test_cost(); print("ok cost model"); test_phase2(); print("ok phase 2"); test_us_geo(); print("ok US location filter")
