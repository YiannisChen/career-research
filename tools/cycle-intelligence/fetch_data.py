"""Download public data to the git-ignored cache. Needs network: fred.stlouisfed.org, alfred.stlouisfed.org, raw.githubusercontent.com, www.federalreserve.gov."""
import datetime as dt, json, re, subprocess
from concurrent.futures import ThreadPoolExecutor
from series import FRED, INDEED, RAW

SEP_DATES = "20131218 20141217 20151216 20161214 20171213 20181219 20191211 20201216 20211215 20221214 20231213 20241218 20251210 20260617 20260916 20261209".split()

def get(url, dest):
    r = subprocess.run(["curl", "-sfL", "--retry", "3", "-m", "60", "-o", str(dest), url])
    return dest.name, r.returncode == 0

def main():
    (RAW / "sep").mkdir(parents=True, exist_ok=True)
    jobs = [(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}", RAW / f"{s}.csv") for s in FRED]
    jobs += [(INDEED + f, RAW / f) for f in ("aggregate_job_postings_US.csv", "job_postings_by_sector_US.csv")]
    jobs += [(f"https://www.federalreserve.gov/monetarypolicy/fomcprojtabl{d}.htm", RAW / "sep" / f"{d}.htm") for d in SEP_DATES]
    (RAW / "vintages").mkdir(exist_ok=True)
    # first-published payroll history as it stood at each quarter end, 2012 onward
    ends = [d for d in (dt.date(y, m, 28) for y in range(2012, 2027) for m in (3, 6, 9, 12)) if d <= dt.date.today()]
    jobs += [(f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=CES6054150001&vintage_date={d}", RAW / "vintages" / f"{d}.csv") for d in ends]
    with ThreadPoolExecutor(5) as ex:
        res = dict(ex.map(lambda j: get(*j), jobs))
    (RAW / "retrieved.json").write_text(json.dumps({"date": dt.date.today().isoformat(), "ok": res}, indent=1))
    print("fetched", sum(res.values()), "of", len(res), "| failed:", [k for k, v in res.items() if not v])

if __name__ == "__main__":
    main()
