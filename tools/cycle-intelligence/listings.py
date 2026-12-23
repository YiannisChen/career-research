"""Intern and new-grad listings, Aug 1 to Dec 23 of 2023-2026, from the public SimplifyJobs lists. Aggregates only.

Collection changed between 2024 and 2025 (automated ingestion: 2,386 -> 11,356 intern rows), so raw counts are never compared across that line.
Usable: shares inside a year, month-of-posting inside a year, and 2025 vs 2026 for companies present in both years. A listing is not a hire.

Cache: git clone --filter=blob:none https://github.com/SimplifyJobs/{Summer2027-Internships,New-Grad-Positions} and, for each year Y,
git show $(git rev-list -1 --before=Y-12-23T23:59Z HEAD):.github/scripts/listings.json > data/raw/cycle-intelligence/listings/<repo>-Y-12-23.json
"""
import json, re
import pandas as pd
from us_geo import is_us
from series import OUT, RAW

YEARS = (2023, 2024, 2025, 2026)
SW = re.compile(r"software|\bSWE\b|\bSDE\b|developer|full.?stack|back.?end|front.?end|machine learning|\bML\b|\bAI\b|data engineer|infrastructure|platform eng", re.I)
AI = re.compile(r"\bAI\b|artificial intell|\bML\b|machine learning|\bLLM|generative|\bagent(?:ic|s)?\b|deep learning", re.I)
AGENT = re.compile(r"\bagent(?:ic|s)?\b|\bLLM|generative|gen ?ai|applied ai|ai engineer|ai application", re.I)
PHD = re.compile(r"ph\.?d", re.I)
GROUP = {"Big Tech": "Google|Microsoft|Amazon|Meta|Apple|NVIDIA|Oracle|IBM|Cisco|Intel|AMD|Qualcomm|Adobe|Salesforce|Netflix|Tesla|Uber",
         "AI infrastructure": "CoreWeave|Crusoe|Lambda|Together AI|Baseten|Modal|Cerebras|Cerebras Systems|Tenstorrent|SambaNova|Groq|Nebius|Fireworks AI",
         "AI labs and applications": "OpenAI|Anthropic|Cohere|Scale AI|Harvey|Sierra|Decagon|Cognition|Abridge|Glean|Perplexity|ElevenLabs|Writer|Replit|Cursor|Anysphere|Hebbia|Mercor|Snorkel AI|Character.ai|xAI|Suno|Runway",
         "Data platforms and SaaS": "Databricks|Snowflake|MongoDB|Datadog|Cloudflare|ServiceNow|Workday|Atlassian|Okta|Twilio|Box|Dropbox|Figma|Notion|Rubrik|Nutanix|Palo Alto Networks|CrowdStrike|Zscaler|Intuit|Autodesk|Splunk|HubSpot|Asana|GitLab|Confluent|Verkada|Samsara|Gusto|Rippling|Veeva|Appian|UiPath|C3.ai|C3 AI",
         "Traditional enterprise": "JPMorgan Chase|JPMorganChase|J.P. Morgan|Goldman Sachs|Morgan Stanley|Bank of America|Citi|Citigroup|Wells Fargo|Capital One|American Express|Visa|Mastercard|Fidelity|Fidelity Investments|State Farm|Allstate|Liberty Mutual|Progressive|Travelers|Walmart|Target|Home Depot|The Home Depot|Lowe's|Costco|John Deere|Caterpillar|General Motors|Ford|Ford Motor|Honeywell|GE Aerospace|GE Healthcare|GE Vernova|Siemens|Johnson & Johnson|Pfizer|Merck|Eli Lilly|UnitedHealth Group|Optum|CVS Health|Disney|The Walt Disney Company|Comcast|Verizon|AT&T|T-Mobile|FedEx|UPS|Nike|PepsiCo|ExxonMobil|Chevron|Shell|S&P Global|Moody's|BlackRock|Charles Schwab|PayPal|Nationwide|USAA|Geico|GEICO|Medtronic|Abbott|Thomson Reuters|Bloomberg"}
# many of these jobs need US citizenship or a clearance, so a rise here is not a rise for an F-1 student
GROUP["Defense and aerospace"] = "RTX|Raytheon|L3Harris Technologies|L3Harris|Northrop Grumman|Lockheed Martin|The Boeing Company|Boeing|General Dynamics|General Dynamics Information Technology|General Dynamics Mission Systems|Booz Allen|Booz Allen Hamilton|Shield AI|Anduril|Anduril Industries|SpaceX|Leidos|SAIC|CACI|BAE Systems|Peraton|MITRE|ManTech|Blue Origin|Palantir|Parsons|KBR|Sierra Nevada|Sierra Nevada Corporation|Johns Hopkins Applied Physics Laboratory|Draper|AeroVironment|HII|Textron|Collins Aerospace"
G = {n.lower(): g for g, s in GROUP.items() for n in s.split("|")}

def load():
    out = []
    for k, n in (("intern", "summer2027-internships"), ("new grad", "new-grad-positions")):
        for y in YEARS:
            f = RAW / "listings" / f"{n}-{y}-12-23.json"
            if not f.exists(): return None
            d = pd.DataFrame(json.loads(f.read_text())); d["date"] = pd.to_datetime(d.date_posted, unit="s"); d = d[d.date >= f"{y}-08-01"]
            d = d[d.locations.map(is_us)]          # the lists also carry Canadian and remote-abroad rows
            out.append(pd.DataFrame(dict(kind=k, year=y, company=d.company_name.str.strip(), title=d.title, date=d.date, loc=d.locations.map(lambda x: "; ".join(x) if isinstance(x, list) else str(x)))))
    d = pd.concat(out, ignore_index=True); d = d[d.title.str.contains(SW)].copy()
    d["key"] = d.company.str.lower(); d = d.drop_duplicates(["kind", "year", "key", "title", "loc"])
    d["ai"], d["agent"], d["phd"], d["group"] = d.title.str.contains(AI), d.title.str.contains(AGENT), d.title.str.contains(PHD), d.key.map(G).fillna("其他")
    return d

def main():
    d = load()
    if d is None: print("no listing cache; keeping the committed tables"); return
    a = d.groupby(["kind", "year"]).agg(software_listings=("ai", "size"), companies=("key", "nunique"), ai_title_pct=("ai", "mean"), agent_llm_title_pct=("agent", "mean")).reset_index()
    a[["ai_title_pct", "agent_llm_title_pct"]] = (100 * a[["ai_title_pct", "agent_llm_title_pct"]]).round(1); a["comparable_with"] = a.year.map(lambda y: "2023-24 only" if y < 2025 else "2025-26 with care"); a.to_csv(OUT / "listing_shares.csv", index=False); print(a.to_string())
    r = []
    for k, q in d[d.year >= 2025].groupby("kind"):
        both = set(q[q.year == 2025].key) & set(q[q.year == 2026].key); q = q[q.key.isin(both)]
        for g, z in [("全部", q), ("全部，不含国防航天", q[q.group != "Defense and aerospace"])] + list(q.groupby("group")):
            t = pd.crosstab(z.key, z.year).reindex(columns=[2025, 2026], fill_value=0); u = z.drop_duplicates(["year", "key", "title"]).groupby("year").size(); w = z[z.year == 2026]; w5 = z[z.year == 2025]
            r.append(dict(kind=k, group=g, companies=len(t), n_2025=t[2025].sum(), n_2026=t[2026].sum(), change_pct=100 * (t[2026].sum() / t[2025].sum() - 1), change_pct_unique_titles=100 * (u.get(2026, 0) / u.get(2025, 1) - 1), median_company_change=(t[2026] - t[2025]).median(), top5_gain=int((t[2026] - t[2025]).nlargest(5).sum()), companies_up_pct=100 * (t[2026] > t[2025]).mean(), companies_down_pct=100 * (t[2026] < t[2025]).mean(), ai_pct_2025=100 * w5.ai.mean(), ai_pct_2026=100 * w.ai.mean(), agent_llm_2026=int((w.agent & ~w.phd).sum())))
    r = pd.DataFrame(r).round(1); r.to_csv(OUT / "listing_same_company.csv", index=False); print(r.to_string())
    m = []
    for (k, y), z in d.groupby(["kind", "year"]):
        for g, w in [("全部", z)] + ([(g, w) for g, w in z.groupby("group") if g != "其他"] if y >= 2025 else []):
            c = {f"by_{x}": round(100 * (w.date < f"{y}-{x}").mean(), 1) for x in ("09-01", "10-01", "11-01", "12-01")}; m.append(dict(kind=k, year=y, group=g, n=len(w), median_date=f"{w.date.median():%m-%d}", **c))
    m = pd.DataFrame(m); m.to_csv(OUT / "listing_timing.csv", index=False); print(m.to_string())
    ST = {"旧金山湾区": r"San Francisco|\bSF\b|San Jose|Palo Alto|Mountain View|Sunnyvale|Santa Clara|Menlo Park|Redwood|San Mateo|Cupertino|Fremont|Foster City|Oakland|Berkeley|Pleasanton", "西雅图": r"Seattle|Bellevue|Redmond|Kirkland", "纽约": r"New York|NYC|Jersey City|Brooklyn", "德州": r", TX|Austin|Dallas|Houston|Plano", "Remote": r"remote"}
    z = d[d.year >= 2025]; L = [dict(kind=k, year=y, region=n, listings=int(w["loc"].str.contains(p, case=False).sum()), pct=round(100 * w["loc"].str.contains(p, case=False).mean(), 1), ai_pct=round(100 * w[w["loc"].str.contains(p, case=False)].ai.mean(), 1)) for (k, y), w in z.groupby(["kind", "year"]) for n, p in ST.items()]
    L = pd.DataFrame(L); L.to_csv(OUT / "listing_geography.csv", index=False); print(L.to_string())

if __name__ == "__main__": main()
