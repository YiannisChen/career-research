# Career Cycle Intelligence — Technical & Research Specification (TSD)
版本：v1.0 · 2026-12-24 · implementation-ready specification (not implemented)
对应 [PRD](cycle-intelligence-prd.md)，保留现有研究和数据规则。

## 1. Pipeline
```text
Source inventory -> fetch / provenance -> validate definitions / dates
 -> frequency alignment / transforms -> historical tests / rolling forecasts
 -> rate expectation ledger + cohort scenarios + AI regime checks
 -> opportunities / monitoring triggers -> dated report + decision review
```
Prefer Python (pandas, numpy, statsmodels/scipy, matplotlib), existing repo dependencies and CSV/Parquet as appropriate. No need to create app or dashboard service. Provide runnable scripts/requirements with versions if new dependencies needed; prefer non-paid public sources. Don't commit secrets, credentials, restricted raw market data, private JD text, candidate data, or personal communications. Respect source license/terms.

## 2. Schema & files
Suggested directory `data/cycle-intelligence/`, code under `tools/cycle-intelligence/`. Inspect existing repo instructions before creating files.
| table | keys and required fields |
|---|---|
| source_manifest.csv | source_id, provider, exact_url, title, series_id, access_status, published_at, retrieved_at, vintage_date, source_grade, license_notes, coverage, limitations |
| series_dictionary.csv | series_id, concept, unit, frequency, seasonal_adjustment, population, geography, start, end, transformation, source_id, break_notes |
| observations.csv | series_id, observation_period, value, unit, published_at/available_at (Unknown allowed), vintage_date, source_id; only if allowed by license |
| forecasts.csv | forecast_id, provider, instrument/variable, forecast_type (SEP median/market-implied/sell-side/base/alternative), published_at, as_of, target_period, value/value_low/value_high, units, basis (annual average/year-end target/midpoint/effective), source_id, confidence_notes, status; Unknown for unpublished target |
| cohort_inputs.csv | origin_group, degree_level, CIP_field, geography, cohort_year, metric (applications/offers/yield/new_enrollment/total_enrollment/completions), count_or_rate, denominator, sample, source_id, as_of |
| lag_results.csv | predictor, outcome, change_definition, horizon, period_start/end, regime, n, effect_estimate, CI_or_SE, OOS_baseline_metric, OOS_model_metric, test_config, limitation |
| signal_cards.csv | signal_id, hypothesis, metric(s), baseline_period, direction, candidate_horizon, threshold_rule, evidence_level, observed_asof, source_ids, action_if_valid, invalidation, next_review, status |
| hypotheses_review.md | H1–H6, original claim link, supporting evidence, contrary evidence, current status, what would update, dated forecasts / append-only |
Store restricted data locally if permitted, not repository; record how to regenerate. Distinguish missing values, zero and not applicable. If source provides only graph or qualitative forecasts, keep that grain, do not digitize guessed figures. All period conventions explicit. If timestamp unavailable, do not claim true real-time backtest; label revised-vintage exploratory.

## 3. Source plan: authoritative first
- Monetary policy: Fed FRED [FEDFUNDS](https://fred.stlouisfed.org/series/FEDFUNDS), [PCEPILFE](https://fred.stlouisfed.org/series/PCEPILFE), [GDPC1](https://fred.stlouisfed.org/series/GDPC1), [UNRATE](https://fred.stlouisfed.org/series/UNRATE), lending conditions [SLOOS](https://www.federalreserve.gov/data/sloos.htm), credit spread [BAMLC0A0CM](https://fred.stlouisfed.org/series/BAMLC0A0CM); [ALFRED](https://alfred.stlouisfed.org/) vintages when available. NBER recession dates. Add policy surprises/financial conditions if verified and accessible, not necessary to baseline.
- Labor: BLS [JOLTS](https://www.bls.gov/jlt/) openings/hires/layoffs/rates by industry, CES [CES6054150001](https://fred.stlouisfed.org/series/CES6054150001) computer systems design payrolls, OEWS/CPS/ACS shares and wage/occupation data. [Indeed/FRED SWE postings](https://fred.stlouisfed.org/series/IHLIDXUSTPSOFTDEVE) from 2020 only, not hires; [NY Fed recent graduates](https://www.newyorkfed.org/research/college-labor-market) since 1990 age 22–27 with bachelor's+ (not international CS placement). Existing repo JD/real hire evidence.
- Rates expectations: [FOMC SEP](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm), [JPMorgan Global Research](https://www.jpmorgan.com/insights/global-research), [Goldman Sachs Insights](https://www.goldmansachs.com/insights), [Morgan Stanley Ideas](https://www.morganstanley.com/ideas), UBS and Barclays official research, Reuters polls with as-of and respondent populations, public CME FedWatch/futures/OIS if available and methodology documented. These are discovery entry points, not evidence of a specific forecast or coverage. Never combine J.P. Morgan and JPMorgan Chase as two independent forecasters. If public bank report only reaches 2027, 2028–29 unknown; long-run neutral estimates are not year-specific forecasts. Market-implied rates include risk premia and assumptions; meeting probabilities not probabilities of career success. No impersonating or bypassing paywalls.
- Supply: IIE Open Doors/CGS, NCES IPEDS completions CIP 11/14 and appropriate degree categories for CS/engineering, SEVIS, official university outcomes, Census ACS. International categories differ (nonresident alien, F-1, foreign-born); avoid merging incompatible populations. Immigration: DHS/USCIS/Federal Register/current court status and official DSO. 
- AI: Census BTOS wording change 2025-11; use same question regime, BLS occupational data and credible papers with conflicting outcomes, SEC/IR, disclosed business metrics, company hiring and actual payroll, reliable VC research. Distinguish AI product sales and infrastructure spend, AI-exposed vs AI-specific roles.
- Use sources already in repo as leads, re-check high-impact claims and cite underlying primary data. Search summaries alone are not verified data.

## 4. Historical panel & transformations
- Time horizon: 2012-01 through latest available 2026, plus 2007–2011 if accessible; frequency monthly for monthly series, quarterly for GDP/NY Fed, yearly for degree cohorts. Do not interpolate annual graduation data into monthly values or treat repeated quarterly observations as independent. Preserve date of release; enforce publication <= forecast origin for prospective tests; no forward fills across structural gaps.
- Align actual common intervals by series pair. Transform rate in pp/bps changes over defined horizon; posting/employment levels to log growth or YoY (if positive), unemployment/hires rates to pp and changes; exclude missing period for each test. Distinguish openings/hires flows and stocks; index 100 at fixed baseline vs % change. Document seasonal adjustment, revisions and methodology shifts.
- Regimes as pre-specified analytical windows: 2012–19, 2020–21 pandemic, 2022–26 tightening/AI (subdivide if data support), optional 2007–11; label break around Nov 2022 as descriptive, not identified causal treatment. Include non-tech comparator; show count/SOC limitations, alternative windows as sensitivity only.
- Use chart captions for date range, N/frequency, source, unit, definition (broader proxy), and actual vs forecast. Prefer vertically aligned panels, no deceptive dual axes.

## 5. Lead–lag experiments & event studies
1. Descriptive correlations: choose direction in advance (rate or financing change at t vs labor outcome change t+h); horizons h={0,3,6,9,12,18,24} months or corresponding quarterly horizons. Include reversed timing/placebo to expose policy responding to labor. Show sign, n and uncertainty; autocorrelated data use HAC/Newey-West or block bootstrap; use contiguous valid pairs, not count repeated quarterly values. Mark multiple comparisons exploratory, report full grid, not only max.
2. Event windows: verified rate peaks/first hike/first cut episodes incl. 2008 (if available), 2015–18, 2019, 2020, 2022–23, 2024–26. Plot normalized labor changes [-6,+18] months where observations permit. Identify disinflationary easing versus recessionary easing with documented data and chronology. Missing future horizons right-censored, not treated as 0. Report dispersion; avoid making up universal lag.
3. Forecast benchmark: target incremental 3/6/12-month change or explicitly defined recovery event; compare no-change, historical mean/mean-reversion (and simple AR if adequate) against parsimonious rate/credit+growth models. Rolling or expanding origin with publication lags and no normalization based on future data; time-based split only. For numeric predictions report MAE/RMSE and directional accuracy; for event predictions precision/recall + Brier if enough examples. Show baseline, n, train/test dates and sensitivity. Restrained complexity for 2020+ data; no ML for the sake of ML.
4. Optional robustness: local projections / distributed-lag regressions with pre-specified controls (inflation, growth, credit, pandemic), HAC uncertainty if enough observations; no causal claim unless endogeneity addressed by credible identification. If sample too small, use descriptive data only and explain.
5. Structural break: compare coefficients/sign/OOS skill before and after predefined windows. Carefully compare similar job/occupation definitions and broader control. A break test with low power is not evidence of invariance. Document whether evidence indicates rates are weak timing signals for actual hiring, especially new grad.

## 6. Forecast consensus model
Use snapshot as of 2026-12-24 or actual next-session retrieval date indicated. Capture individual forecasts with exact horizon, quote basis, date, rate paths and growth/inflation/unemployment assumptions, revisions relative to prior available snapshot. Convert only where mathematical mapping is unambiguous (target range midpoint); do not convert year-average to December. Report median/range/count from comparable unique providers only; separate institution SEP and market pricing. Show missing values rather than extrapolating 2029. Where institutional long-term forecast unavailable, derive explicitly labeled analyst sensitivity scenarios; no implied institutional endorsement. Translate conditional easing to outcome with backtest horizon uncertainty, not a deterministic rate-to-job conversion.

## 7. Supply cohorts & AI scenarios
Cohort projected completions = new entrants × distribution of completion timing × completion fraction, sum across cohorts/degree/field where available. Use ranges from public evidence or explicit sensitivity; no false precision. Consider program durations, deferrals, work eligibility, domestic grads, laid-off experienced competition, location shifts. Do not equate GCS/IIE enrollment with supply of eligible applicants. For reachable competition proxy, report numerator denominator and unknown categories, do not assign individual probability of offers.
Scenario grid:
- soft landing/disinflationary easing + recruiting growth;
- recessionary easing + reduced hiring;
- sticky inflation/higher for longer;
- AI divergence (investment growth but junior roles stagnant or shrinking, and variant where application hiring grows).
For each list GDP/inflation/policy/funding conditions, target-role demand, supply/visa, recruiting timing implications, supporting signals, downside, and disconfirming signals. Use quantitative thresholds only where calibrated or explicitly provisional; no invented precise chance/offer rate. 
AI-specific: separate changes in tasks, adoption, spend, revenue, vacancies, actual employment by level and visa. Use historical pre/post comparisons as descriptive; AI and macro shocks overlap. At least one credible opposing empirical study where available.

## 8. Candidate signals / actionable monitoring
Test a finite set, not a black-box score: candidate Fed/OIS revision, credit spreads/lending standards, JOLTS tech-adjacent hiring, software postings trend, entry-level/NG/intern unique requisitions, financial-report hiring/headcount, AI paid adoption and international cohort estimates. For each use explicit thresholds derived from baseline distribution if sample allows (e.g., YoY positive for two consecutive periods as provisional, not market law; check seasonal noise and actual hiring). A candidate signal earns high confidence only if multiple regimes and OOS support it; limited sample low confidence. Use single-indicator alerts only as watchlist. Avoid implying mean reversion automatically. Record release vs observation date. Map to Yiannis's windows:
- 2027 Q1–Q2: baseline/prep and early internships, don't delay for a signal;
- 2027 Q3–Q4: 2028 internship applications / school starts (verify openings and eligibility);
- 2028: internship/Co-op and full-time cycle initiation;
- 2029: full-time and market/actual cohort attribution.
Dashboard/report ranks indicators by relevance, freshness, evidence quality and actionability; no automatic task or notification without user request. Suggested review monthly; detailed company openings weekly when recruiting actually begins; policy alert upon effective change. Separate market signals from personal readiness and application funnel. 

## 9. Reproducibility & QA
- If environment supports, implement `fetch_data.py`, `build_panel.py`, `backtest.py`, `make_charts.py` or equivalent single command; document exact build/test, dependencies, source access and cache/licensing. If runtime or source inaccessible, keep scripts where appropriate, record actual blockers, do not label unexecuted output as measured.
- Verify unique keys, coverage, dates sorted, units, transformations checked by hand for at least three points per key series, no impossible negative counts, no future leakage/test fit, no duplicated providers or cohort populations. Verify lag sign with synthetic toy data, report missing observations and common windows. Run scripts and keep concise test/run log. Check charts for visible dates/labels.
- Every numeric claim cited to primary source or clearly secondary; include provenance for generated stats, calculations and model versions; evidence grades primary/secondary/derived/inference/forecast. Check links. Document actual scope achieved, exceptions, dataset license restrictions, caveats. Use small derived summaries rather than restricted data dump.
- Save in separate reviewable branch/PR (suggest research/career-cycle-intelligence-v1), read repository instructions, no force push, no destructive cleanup. Keep decisions and Phase 1B status unchanged; update `RESEARCH-PROGRESS.md` with completed/partial/blocked and link deliverables. Provide PR summary, file list, run result and questions for Yiannis. Review not automatic merge.

## 10. Claude execution checklist
- [ ] Read PRD, TSD, existing brief, journal & source limits.
- [ ] Inventory sources/access + dates; select common historical intervals.
- [ ] P0 history baseline, tests & charts; forecast ledger and raw source references.
- [ ] P0 cohort baseline + recruiting signal/scenario matrix.
- [ ] P1 structural break/deeper data if time allows; otherwise explicitly backlog.
- [ ] Repro checks, audit evidence, update H1–H6 via dated new report, create PR for review.
