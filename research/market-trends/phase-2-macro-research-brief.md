# Phase 2 — Macro, Labor Supply & Career Investment Research Brief
**Prepared 2026-12-24 for next research session (Claude). Status: planned, not completed.** This is a separate workstream; Phase 1B company/product review remains unchanged. Start from [existing macro thesis](2027-us-masters-countercyclical-entry.md), [decision journal](../career-strategy/2026-12-24-us-masters-decision-journal.md), [existing job sample](phase-1b-cross-company-summary.md), and [source limitations](../sources/phase-1b-source-coverage.md).

## Objective
Test rather than confirm the 2026 thesis: whether entering a US STEM master's in Fall 2027 amid shrinking international demand could lead to favorable 2028–29 employment conditions. Main question: how much of any future success is market beta, supply-side beta, industry beta, personal alpha or luck? Research must include evidence against the thesis. Do not select target schools or companies, change the original journal, or assume 2027–29 recovery is certain. General market data are not individual hiring probabilities.

## P0-A — Monetary policy × tech labor historical backtest
Build a monthly/quarterly panel, ideally 2007–2026, with detailed 2012–2026; report common sample windows honestly. Cover GFC (optional longer baseline), 2015–18 normalization, 2019 pivot, pandemic (2020–21), 2022–23 tightening, 2024–26 evolving policy. Distinguish easing caused by disinflation vs recession. Compare US aggregate vs tech vs early-career. Evaluate timing relative to job application season, not just start dates.

| Variable | Source/series | Definition and caveat |
|---|---|---|
| Effective policy rate | [FRED FEDFUNDS](https://fred.stlouisfed.org/series/FEDFUNDS) | monthly effective rate; don't mix with year-end target midpoint without labeling |
| Inflation/output | [FRED PCEPILFE](https://fred.stlouisfed.org/series/PCEPILFE), [GDPC1](https://fred.stlouisfed.org/series/GDPC1) | core PCE YoY, real GDP growth; align release dates |
| Corporate funding | [FRED BAMLC0A0CM](https://fred.stlouisfed.org/series/BAMLC0A0CM), [Fed SLOOS](https://www.federalreserve.gov/data/sloos.htm) | spreads/lending standards; rate alone is not firms' cost of capital |
| General labor | [FRED UNRATE](https://fred.stlouisfed.org/series/UNRATE), [BLS JOLTS](https://www.bls.gov/jlt/) | openings, hires, layoffs, vacancy and hiring rates, industry level |
| Tech-adjacent payroll | [FRED CES6054150001](https://fred.stlouisfed.org/series/CES6054150001) | computer systems design industry employment; not all software engineers |
| Software hiring demand | [Indeed via FRED IHLIDXUSTPSOFTDEVE](https://fred.stlouisfed.org/series/IHLIDXUSTPSOFTDEVE) | index 2020-02-01=100; only since 2020; methodology revised 2022; follow source licensing, store derived summaries and links rather than redistributing restricted data |
| Graduate labor | [NY Fed recent college graduates](https://www.newyorkfed.org/research/college-labor-market) | unemployment/underemployment history since 1990; age 22–27 with bachelor's or above, not necessarily CS/international/MS; by-major table latest period only |
| Occupation-level employment/wage | [BLS OEWS](https://www.bls.gov/oes/) and [CPS](https://www.bls.gov/cps/) | software occupations across industries; SOC methodology changes, sample size, annual data; do not splice discontinuous occupation codes blindly |
| Recession controls | [NBER chronology](https://www.nber.org/research/data/us-business-cycle-expansions-and-contractions) | isolate recession/pandemic |

Methods:
1. Produce time-series plots with rates and labor outcomes in separate aligned panels. Job postings ≠ actual hires; payroll stock ≠ vacancy flow; unemployment ≠ offer rate. Don't label a broad proxy as CS new-grad placement.
2. Examine changes and YoY growth; calculate lagged correlations at 0, 3, 6, 9, 12, 18, 24 months, note sample sizes and uncertainty. Avoid regressions on trending levels. Compare cycle event windows around rate peaks/first cuts; note results can differ by regime. Test whether inflation/growth, financing conditions, pandemic demand and overhiring account for correlations; no causal claim without identification. Guard against look-ahead/data revisions (use ALFRED vintages where available); no retrospective cherry-picking.
3. Compare pre-2020, 2020–22, post-2022 separately. When only a short series is available, do not pretend a 10-year backtest exists. Compare simple no-change/mean-reversion forecasts and any proposed model using rolling/expanding out-of-sample windows; no forced point forecast. Use 2027–29 scenario ranges conditional on rate/growth/AI (soft landing, recessionary easing, sticky inflation, AI-driven divergence).
4. Align 2028 Summer intern openings to 2027 recruiting months and 2029 NG to late 2028 onward; research lead times by employer. Track actual reachable jobs.

**Pilot already verified:** Indeed U.S. software development posting index 76.12 on 2026-09-04 and 82.43 on 2026-12-11 (2020-02-01=100). Source: [Sep](https://fred.stlouisfed.org/graph/?g=1pBu2), [Dec](https://fred.stlouisfed.org/graph/?graph_id=1363265). Suggests recent improvement yet below baseline; no junior or visa split, and two dates are NOT a backtest. NY Fed provides a longer general graduate series, but CS international new-grad placement time series remains Unknown pending work.

## P0-B — Competition supply & placement denominators
Use IIE/CGS/IPEDS/SEVIS, university reports, ACS and official program employment outcomes. Build 2012–26 applicant/offer/enrollment/completion cohorts by CS/engineering, master's/PhD, international/domestic, visa and relevant geographies where available. Forecast 2027–29 completion ranges by typical program lengths/deferments; add domestic CS grads, layoffs/re-entry workers, other entrants; no simple one-to-one mapping of foreign enrollment to job competitors. Compare reachable openings per candidate (proxy if denominator incomplete). School placement rate requires denominator, survey response, employment definition, timing, visa group and sample size; separate full-time/intern, overall jobs vs technical jobs. Do not infer offer probability from postings.

## P0-C — Actual accessible market & recruiting funnel
Reuse 76 employer panel, 267 internship / 35 NG / 423 experienced JD snapshots, not raw private JD text. Add stratified non-tech employers (finance, healthcare, manufacturing, retail enterprise IT) rather than more similar big tech names. Track discrete requisitions, dedup, graduation window, junior/experienced, geography, team, publication/closure, work authorization/sponsorship where explicitly disclosed. Estimate sample coverage and include failed searches; unknown is unknown. Look for real hires and headcount (SEC annual report/earnings), not only job ads. Cross-check USCIS/DHS/DSO for visa/work authorization as-of date, proposed vs effective vs litigated. No unauthorized actions or bypass.

## P1-D — AI structural break: adoption vs jobs
Compare pre/post generative AI, occupation exposure cohorts, entry-level share and senior/junior divergence. Use Census BTOS, BLS, peer-reviewed/NBER/IZA work (include conflicting evidence), real corporate AI revenue and deployments, VC funding. Explicitly separate AI CapEx/compute spending from labor spending, customer adoption from dedicated engineering hires, gross creation from displacement. Research SaaS substitution, productivity, new products and agent orchestration/evaluation/security needs. Test what survives if historic monetary policy relationships fail. Avoid assuming every company hires an agent engineer.

## P1-E — Program cost & opportunity-cost sensitivity
Model H1/H6 using official tuition, scholarship conditions, mandatory fees and living estimates across held offers; after-tax cashflows vs reasonable alternative employment path, not gross compensation. Include delays, currency, unemployment, alternative job/location, no big-tech offer, legal inability to work, and optionality. Compare ranges; not a price target or guaranteed payback.

## P1-F — Decision attribution & research quality
Preserve original 2026 journal. Record dated forecast version, evidence, assumptions and clear falsification threshold; track comparison cohorts. Prior Web3 research relied partly on confidence in team/roadmap (user reflection; project name and outcomes require confirmation). A strong team is evidence of capability, not evidence of token value or commercial demand; do not overlearn from a successful outcome. Use failed examples as well as wins; document alternative explanations, not invented personal history. For career: distinguish correct decision/process from favorable outcome. Keep private application records private. Review 2028 and 2029 against actual data.

## Deliverables / acceptance criteria
- Initial priority: P0-A and P0-B baseline before extending to C–F; if time insufficient state what's incomplete. Add dated Markdown reports under market-trends/, data dictionary and permitted derived metrics under data/, reproducible notebooks/scripts under tools/ if needed. No need to restructure repo.
- Provide sources (original URL, release date, as-of/retrieval date, definition, geography, sample, revisions, restrictions); mark factual vs inferred vs forecast; show unavailable series and failed access explicitly.
- Provide three charts: rates vs industry hiring; rates vs early-career unemployment; 2020+ software job postings vs policy rate. Report historical sample length and structural break. Provide scenario matrix for 2027–29; no unjustified precise hiring rate forecasts.
- Provide one cross-workstream summary: strongest evidence supporting H1–H6, strongest counter-evidence, what remains Unknown, and what next observation could update each. Separate macro report from existing micro company conclusions.
- Preserve Phase 1B review state, existing data/scripts/README; use a reviewable branch/PR if making large changes. Update progress and link reports. 
