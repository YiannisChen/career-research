#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ "${1:-}" == "--offline" ]]; then CYCLE_OFFLINE=1 python3 backtest.py; exit; fi
python3 fetch_data.py && python3 fetch_company.py && python3 build_panel.py && python3 backtest.py && python3 cohort_model.py && python3 supply_segments.py && python3 transmission.py && python3 eligibility.py && python3 sectors.py && python3 listings.py && python3 company_panel.py && python3 cost_model.py && python3 make_charts.py && python3 test_cycle.py && python3 check_reports.py
