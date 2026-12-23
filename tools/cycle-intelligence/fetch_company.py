"""SEC XBRL company facts -> company_annual.csv (values as first reported in a 10-K). Needs network: data.sec.gov."""
import json, subprocess, time
import pandas as pd
from series import OUT, RAW

CIK = dict(MSFT=789019, GOOGL=1652044, AMZN=1018724, META=1326801, AAPL=320193, ADBE=796343, CRM=1108524, NOW=1373715, ORCL=1341439, INTU=896878, NVDA=1045810, NFLX=1065280, WDAY=1327811,
           PANW=1327567, UBER=1543151, SNOW=1640147, DDOG=1561550, NET=1477333, MDB=1441816, PINS=1506293, PLTR=1321655, SNAP=1564408, DASH=1792789, ADSK=769397, EBAY=1065088, PYPL=1633917, IBM=51143)
OLD = {"GOOGL": 1288776}                         # Google Inc. filings before the 2015 holding company
TAGS = {
    "revenue": ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueServicesNet"],
    "rnd": ["ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost", "ResearchAndDevelopmentExpenseSoftwareExcludingAcquiredInProcessCost"],
    "op_income": ["OperatingIncomeLoss"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets", "PaymentsToAcquireOtherPropertyPlantAndEquipment"],
    "acquisitions": ["PaymentsToAcquireBusinessesNetOfCashAcquired", "PaymentsToAcquireBusinessesAndIntangiblesNetOfCashAcquired"],
}

def fetch():
    d = RAW / "sec"; d.mkdir(parents=True, exist_ok=True); bad = []
    for c in list(CIK.values()) + list(OLD.values()):
        r = subprocess.run(["curl", "-sf", "--retry", "3", "-m", "120", "-A", "research-client/1.0", "-o", str(d / f"{c}.json"), f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json"])
        if r.returncode: bad.append(c)
        time.sleep(.2)                            # well under the SEC limit of 10 requests per second
    print("SEC companyfacts:", len(CIK) + len(OLD) - len(bad), "ok | failed:", bad)

def annual(facts, tags):
    """Full-year values from 10-K filings. The earliest filing wins, so later restatements are ignored. Earlier tags in the list win ties."""
    out = {}
    for rank, t in enumerate(tags):
        for f in facts.get("us-gaap", {}).get(t, {}).get("units", {}).get("USD", []):
            if not f["form"].startswith("10-K") or "start" not in f: continue
            if not 345 <= (pd.Timestamp(f["end"]) - pd.Timestamp(f["start"])).days <= 380: continue
            k = (f["filed"], rank)
            if f["end"] not in out or k < out[f["end"]][0]: out[f["end"]] = (k, f["val"], t, f["accn"])
    return out

def build():
    rows = []
    for tk, c in CIK.items():
        fs = [json.loads((RAW / "sec" / f"{x}.json").read_text()) for x in [c] + ([OLD[tk]] if tk in OLD else [])]
        for m, tags in TAGS.items():
            got = {}
            for f in fs: got = annual(f["facts"], tags) | got
            rows += [(tk, fs[0]["entityName"], end, m, v, t, a, k[0]) for end, (k, v, t, a) in got.items()]
    d = pd.DataFrame(rows, columns=["ticker", "entity", "fiscal_year_end", "metric", "value_usd", "xbrl_tag", "accession", "filed"]).sort_values(["ticker", "metric", "fiscal_year_end"])
    d.to_csv(OUT / "company_annual.csv", index=False); print("company_annual.csv:", len(d), "rows"); return d

if __name__ == "__main__":
    fetch(); build()
