# Career Cycle Intelligence — Independent Research Evaluation Benchmark (v1.0)

**Pre-registered: 2026-12-23 America/Los_Angeles (2026-12-24 Asia/Shanghai).** Claude has started research; benchmark is frozen before reviewing its output. Reviewer: ChatGPT / Yiannis. This operationalizes the existing [PRD](cycle-intelligence-prd.md) and [TSD](cycle-intelligence-tsd.md), not new mandatory deliverables beyond their scope. No actual score yet. Review the submitted PR at an immutable head SHA; repeat at a new SHA after revisions, retaining prior scorecards.

## 1. Evaluation principles
- Score research quality, not whether it supports Yiannis's 2026 thesis or predicts a bull market. A strong null/negative result can receive full credit; an optimistic result with weak methods cannot.
- Score only evidence in PR: sources, actual data, executed analyses, explicit limitations and reproducible outputs. Plans, claims of work without evidence, lines of Markdown, tool counts, number of citations, and confident language do not earn research points.
- Distinguish research quality from data availability. A documented genuine data limitation with an appropriate alternative/question left unanswered can earn methodological/provenance points, not points for a missing quantitative result. No penalty solely for unavailable 2029 bank forecasts when properly handled.
- P0 is the required core (85 points); P1 adds depth (15 points) and is optional for the initial session. No extra credit can offset failed Gates. Initial target is P0 acceptance; full acceptance requires P1 too. No uncalibrated probability thresholds for actual career outcomes.

## 2. Hard gates (PASS / PARTIAL / FAIL / NOT APPLICABLE)
All applicable P0 gates must PASS for P0 approval; PARTIAL blocks approval but is not misconduct. No requirement for any specific economic result or invented series.
| Gate | Required evidence | Fail / partial examples |
|---|---|---|
| G1 Provenance & integrity | Every central numeric claim has inspectable original source or labeled secondary source, unit, dates, population and derivation; actual observed data distinguish from scenarios | Unsupported material claims, false data, false citation, denominator wrong; source access honestly blocked with material result absent = PARTIAL |
| G2 Historical work actually executed | At least one actual monetary-policy/labor panel, genuine long-history labor proxy, 2020+ SWE posting series if accessible, quantitative event/lag analysis with output tables/plots | Merely literature summary, no observed data, no event/lag outputs |
| G3 Method validity | Distinguish postings/hires/payroll and rates; transformations, common frequency/period, lag sign, no future leakage, method and sample, baseline/OOS or explicit infeasibility; no causal claims absent identification | Trending levels treated causally, look-ahead yielding "forecast accuracy", fabricated history/merged incompatible series |
| G4 Forecast ledger | Fed and market-implied rate paths (or independently documented infeasibility with evidence); public sell-side search across ≥3 independent institutions, actual horizons/dates/basis; missing 2029 marked Unknown | Extrapolation presented as Goldman/JPMorgan forecast; duplicate JPMorgan Chase/J.P. Morgan; date mismatch or mixing averages with year-end |
| G5 Supply & timing | At least defensible observed supply baseline, scenario bounds or quantified missing inputs; distinction between international enrollment and job seekers; maps 2028 intern to 2027 recruiting and NG to its real application window | 22% enrollment drop equals 22% fewer competitors; claims individual offer rate from broad proxy |
| G6 Counter-evidence | Evidence against or limits of H1–H6; at minimum includes recessionary easing, sticky rates, AI/early-career divergence; explicitly identifies untested hypotheses and reversible assumptions | Confirmation-only report, omitted reasonable competing explanation |
| G7 Reproducibility / workflow | Code/commands, dependency details, validation/run log, machine-readable permissible results, source inventory; independently reproduce selected outputs or explain unavailable licensed source and provide reproducible permitted alternative. Existing original journal/Phase 1B preserved; reviewable PR, no secrets/restricted data | Unexecuted code represented as executed, unexplained numerical mismatch, overwriting journal or source license violations |
Critical violations (material fabrication, misrepresented execution, deliberate future leakage, exposed secrets/private restricted data, destructive changes): REJECT irrespective of score. Suspected issues should be investigated, not automatically alleged. A corrected submission must be re-reviewed.

## 3. Fixed 100-point rubric
Each atomic item is scored 0 / half / full (half rounded only at totals to 0.5), with full requiring all stated observable evidence, half when substantive but incomplete/limited, zero absent/invalid. Citation counts are not a quality proxy. If unavailable, record blocker; don't reweight. Record evidence path/line, source link, and rationale for every item.

### P0 (85 points)
| ID | Criterion | Points | Full-credit observable evidence |
|---|---|---:|---|
| A1 | Source/data inventory | 5 | series/source manifest with coverage, frequency, retrieval, release/vintage, definitions/restrictions and failed access |
| A2 | Data quality & spot accuracy | 5 | units, transformations, missing/duplicates/date coverage checked; independent numeric audit passes as described below |
| A3 | Reproducible execution | 5 | actual code/run log, dependency/run instructions, outputs regenerate within declared tolerances, licensed inputs handled correctly |
| B1 | Historical coverage & charts | 6 | actual long-history proxy since at least 2012 or best available with gap, shorter SWE series separate, aligned charts and era/event table, early-career series distinguished |
| B2 | Quantitative lead-lag | 8 | full candidate horizon grid with sign/time units/common intervals/sample size/uncertainty, reverse timing or placebo, meaningful comparisons rather than cherry-picked highest correlation |
| B3 | Macro event comparison | 6 | verified rate-cycle events, comparable windows with censorship/dispersion, recessionary vs disinflationary distinction, 2020 shock and 2022 tightening |
| B4 | Validation & confounders | 7 | genuine chronological OOS and naive benchmark metrics where enough data, no future leakage, confounding/alternative models & regime sensitivity; if infeasible report sample and avoid prediction claim |
| B5 | Interpretation | 3 | effect direction, magnitude/range, unstable/null findings, no causal or probability overstatement |
| C1 | Fed & market expectations | 5 | dated SEP and market pricing, rate measure and horizon clear; compare comparable values, revisions if available |
| C2 | Sell-side forecast ledger | 5 | verifiable attempts across ≥3 independent named institutions; actual public source forecasts with dates/time horizon or explicitly unavailable; no synthetic forecast attributed to bank |
| C3 | Forward uncertainty | 4 | comparable forecast range/count, unknown 2029 fields, clearly labeled conditional analytical scenarios vs institutional estimates |
| D1 | Cohort baseline | 5 | observed admissions/enrollment/completions by degree and CS/engineering where available; coverage/definitions verified; no conversion of all int'l enrollment into job competitors |
| D2 | Supply projection | 5 | transparent 2027–29 cohort timing/ranges with durations, completion/deferment, alternatives and sensitivity, documented missing data |
| D3 | Reachable competition | 3 | visa/eligibility/source limitations, distinguish actual hires, vacancies and candidate denominator; no invented placement rates |
| E1 | Scenarios and timeline | 4 | four required regimes with observable conditions and implications for 2027 internship applications and 2028–29 full-time applications; no deterministic rate-to-offer mapping |
| E2 | Lead-lag opportunity cards | 4 | tested candidate signals with evidence/candidate horizon, provisional vs calibrated thresholds, false-positive risk, disconfirmation, cadence, conditional actions |
| E3 | H1–H6 review & clarity | 3 | concise evidence and opposing evidence/invalidation per hypothesis, Unknown/Partial on missing, explicit next check, report links and state |
| E4 | Completeness & handoff | 2 | report/data/code/PR links, completed vs partial vs blocked, no rewriting earlier records, clear next steps |

P0 domain maxima: A 15, B 30, C 14, D 13, E 13 = 85.

### P1 (15 points)
| ID | Criterion | Points | Full-credit observable evidence |
|---|---|---:|---|
| F1 | AI structural break | 6 | credible pre/post comparisons and non-AI comparator, senior/junior differentiation; sources of opposing empirical evidence and confounds; no forced causal inference |
| F2 | Corporate transmission | 4 | real data connecting funding / financial and business measures to actual hire/headcount/role postings across relevant industries; distinguish capex & labor |
| F3 | Education ROI sensitivity | 3 | auditable net cost, taxes/opportunity cost and outcome ranges, downside and alternate path; no gross salary as cash payback |
| F4 | Attribution review | 2 | dated follow-up, explicit beta/alpha/luck comparison and counterfactual limitation; original journal remains unchanged |

## 4. Independent reviewer test protocol (not self-score)
1. Freeze PR number, head SHA, base SHA, evaluation date and PRD/TSD versions. Read diff first; confirm required deliverables, inspect actual machine-readable data and plots, compare against original records.
2. Numeric audit: pick at least 12 central numerical claims or all if fewer, including largest/most consequential claim from every present P0 domain, a predictive claim, and one negative finding if present. Use reproducible selection for remaining items (sorted claims, deterministic SHA seed or documented fixed order). For each record claim, repo path/line, source URL, source table/value, time/units/denominator, calculation, pass/error/blocked. Include ≥3 directly recomputed derived figures if available, not just checking links. Target ≥90% correct of auditable sample plus all decision-critical claims correct; blocked items reported separately, cannot pass through being excluded if critical. Tolerances for published rounded values match source precision; computed numbers default within display rounding, reproduction exact where deterministic or documented numerical/stochastic tolerance. Any material error affecting conclusion blocks G1 until corrected.
3. Data audit: independently check at least 3 observations per key series (early/mid/latest; exact count if available), duplicate keys, units/period/date range, missingness and transformations; confirm real-time claim only with adequate vintages/availability. Check forecast ledger rows against underlying reports, at least Fed, one market source and each cited sell-side provider; verify 2029 unknowns and no double-count.
4. Code audit: run documented pipeline or representative subset in clean execution context, capture command, environment, log and output hashes/values. Compare at least 3 representative reported lag/event/OOS values (all if fewer). If provider access/licensing prevents rerun, ask for permitted fixture/input manifest and verify transformations/limited subset; not equivalent to full independent reproduction. If insufficient data, do not mark fully reproduced. 
5. Adversarial statistical audit: test lag convention via simple synthetic shift; inspect split/feature/target alignment, future dates and normalizations; verify naive benchmark metric and OOS dates; test at least one sensitivity/alternative interval if feasible. Do not demand significance or best model. Look for structural break, reverse causation, small N and multiple testing. Confirm NG timing/recruiting eligibility and supply denominator.
6. Challenge strongest bullish and bearish conclusion. Can same evidence support another explanation? Record strongest disconfirming case; audit opportunity cards for falsifiability and actions which genuinely change vs generic monitoring. Separate actionable signals from interesting research.
7. Issue final report with per-item points, gate status, evidence, findings severity, required fixes and decision. Don't merge PR automatically. Keep prior score and re-review diff after corrections; use identical rubric unless a separately dated scope change is documented.

## 5. Acceptance levels
- **P0 PASS / initial research accepted:** all applicable P0 gates pass, P0 ≥72/85 (~85%), every domain ≥60% of its domain maximum (A≥9, B≥18, C≥8.5, D/E≥8 after rounding to 0.5); P1 may be incomplete. Report P0 and global score separately; no penalizing initial P0 acceptance for unstarted P1.
- **FULL PASS:** P0 passes, total ≥85/100 and P1 ≥9/15.
- **REVISION REQUIRED:** no critical breach but any required gate partial/fail, P0 below threshold or domain floor. Report specific minimal remediation and priority.
- **REJECT:** confirmed critical breach described above. Do not equate statistical null result or honest data gaps with rejection.
- **NOT YET EVALUATED:** no submitted PR/head with evidence.

These numerical thresholds are reviewer-designed v1.0 quality standards, not externally calibrated predictions of employment success. Future revisions should be preregistered separately; do not change them after seeing Claude's conclusions.

## 6. Review scorecard template
```text
PR / reviewed SHA / date:
PRD/TSD version:
Gate G1..G7 (each + evidence):
P0 A__/15 B__/30 C__/14 D__/13 E__/13 = __/85
P1 F__/15
Total: __/100
Numeric audit pass / fail / blocked, actual claims and links:
Independent reproduction (full/partial/not run), commands/output:
Supported / contradicted / unknown H1..H6:
Top 3 strongest findings:
Top 3 counter-evidence:
Critical/Major/Minor issues, paths/lines, remediation:
Decision: P0 PASS | FULL PASS | REVISION REQUIRED | REJECT | NOT YET EVALUATED
Remaining P1 / blockers / next review:
```
Feedback priority: Critical = invalidates trust or privacy; Major = threatens decisions or a gate/domain; Minor = presentation/clarity not affecting inference. A major defect may be tolerated only if it does not violate a gate, score threshold or a decision-critical claim; document explicit limits.
