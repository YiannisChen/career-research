"""Build comparable 2024-2027 entry-level SWE listing tables from the recovered snapshots (data/raw/hist_*.json).

Listing-only metadata: a row proves that a tracker listed a title and URL on a date, not what the JD said.
date_posted is the tracker's own first-listing stamp, not the employer's posting date.
Outputs in data/history/: listings_targets.csv, company_cycle.csv, cycle_summary.csv.
"""
import collections, csv, datetime as dt, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
import sys; sys.path.insert(0, str(ROOT / "tools")); import level as LV
RAW = ROOT / "data" / "raw"; OUT = ROOT / "data" / "history"
TARGETS = {"Google": r"google", "Microsoft": r"microsoft", "Meta": r"meta|facebook", "Apple": r"apple", "Amazon": r"amazon( web services)?|aws", "NVIDIA": r"nvidia",
    "Databricks": r"databricks", "Snowflake": r"snowflake", "ServiceNow": r"service ?now", "Adobe": r"adobe", "Salesforce": r"salesforce", "Stripe": r"stripe", "Datadog": r"datadog",
    "Cloudflare": r"cloudflare", "MongoDB": r"mongodb", "Oracle": r"oracle", "Uber": r"uber", "LinkedIn": r"linkedin", "Palantir": r"palantir( technologies)?", "OpenAI": r"openai",
    "Anthropic": r"anthropic", "Scale AI": r"scale ai", "Glean": r"glean", "Capital One": r"capital one", "Intuit": r"intuit", "Atlassian": r"atlassian", "Cisco": r"cisco( systems)?", "IBM": r"ibm", "Qualcomm": r"qualcomm", "Intel": r"intel"}
TARGETS = {k: re.compile(rf"^({v})(,? inc\.?)?$", re.I) for k, v in TARGETS.items()}
SWE = re.compile(r"software|\bSWE\b|\bSDE\b|back.?end|full.?stack|front.?end|machine learning engineer|\bML engineer|\bAI\b.{0,20}engineer|engineer.{0,20}\bAI\b|platform engineer|infrastructure engineer|data engineer|developer|member of technical staff|site reliability|production engineer", re.I)
NOT = re.compile(r"hardware|mechanical|electrical|\bASIC\b|\bFPGA\b|silicon|product manag|program manag|designer|technician|sales|solutions? (engineer|architect)|support|analyst|consultant|quantitative (research|trad)|\bsenior\b|\bsr\.?\b|\bstaff\b(?! -)|principal|\bmanager\b|\bdirector\b|\blead\b|\bII\b|\bIII\b", re.I)
AI = re.compile(r"\bAI\b|machine learning|\bML\b|deep learning|\bLLM|generative|agent", re.I)
INFRA = re.compile(r"infrastructure|platform|distributed|cloud|systems|reliability|database|back.?end", re.I)
US = re.compile(r", (AL|AK|AZ|AR|CA|CO|CT|DE|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY|DC)\b|United States|\bUSA?\b|^(NYC|SF|Remote|Remote in USA|New York|San Francisco|Seattle)$")
NONUS = re.compile(r"Canada|, UK|London|India\b|Ireland|Poland|Germany|, ON\b|, BC\b", re.I)
def day(x): return dt.date.fromtimestamp(x["date_posted"])
def cycle(kind, x):
    t = x["title"]; d = day(x)
    if kind == "intern":
        # a year written in the title beats the tracker's term tag, which is sometimes stale or lists many terms
        ty = [int(y) for y in re.findall(r"\b(202[3-9])\b", t)]
        if ty and re.search(r"intern|co-?op|resident", t, re.I) and not re.search(r"graduat|class of|grads?\b", t, re.I):
            if re.search(r"\b(fall|winter|spring)\b|co-?op", t, re.I) and not re.search(r"summer|intern", t, re.I): return None, ""
            return min(ty), "title year"
        ys = {int(m[1]) for s in x.get("terms") or [] if (m := re.match(r"Summer (20\d\d)", s))}
        return (min(ys), "tracker term") if ys else (None, "")
    m = re.search(r"\b(202[4-8])\b", t)
    if m: return int(m[1]), "title year"
    return d.year + (d.month >= 7), "inferred from first-listed date"
def load():
    for kind in ("intern", "new_grad"):
        for x in json.loads((RAW / f"hist_{kind}.json").read_text()):
            t = x.get("title") or ""; locs = x.get("locations") or []
            if not x.get("date_posted") or not SWE.search(t) or NOT.search(t) or x.get("is_visible") is False: continue
            if not any(US.search(l) and not NONUS.search(l) for l in locs): continue
            if kind == "new_grad" and re.search(r"\bintern(ship)?\b|co-?op", t, re.I): continue
            c, how = cycle(kind, x)
            if c is None or not 2024 <= c <= 2027: continue
            co = x["company_name"].strip().lstrip("🔥 ").strip()
            tgt = next((k for k, p in TARGETS.items() if p.search(co)), "")
            yield dict(kind=kind, cycle=c, cycle_basis=how, company=tgt or co, target=bool(tgt), title=t, locations="; ".join(locs)[:160], first_listed=day(x).isoformat(),
                url=x["url"].split("?utm")[0].split("&utm")[0], sponsorship_tag=x.get("sponsorship") or "", degrees="; ".join(x.get("degrees") or []),
                level_by_title=LV.classify(t)[0] if kind == "new_grad" else "实习", first_snapshot=x["first_snapshot"], first_sha=x["first_sha"][:12], last_snapshot=x["last_snapshot"])
def write(name, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(name, len(rows))
def main():
    seen, R = set(), []
    for r in sorted(load(), key=lambda r: r["first_listed"]):
        k = (r["kind"], r["cycle"], r["company"], re.sub(r"\W+", " ", r["title"].lower()).strip(), r["url"].split("?")[0])
        if k not in seen: seen.add(k); R.append(r)
    write("listings_targets.csv", [r for r in R if r["target"]])
    G = collections.defaultdict(list)
    for r in R:
        if r["target"]: G[(r["company"], r["kind"], r["cycle"])].append(r)
    write("company_cycle.csv", [dict(company=c, kind=k, cycle=y, listings=len(v), distinct_titles=len({r["title"].lower() for r in v}), first_listed=v[0]["first_listed"],
        first_listed_explicit_cycle=next((r["first_listed"] for r in v if r["cycle_basis"] != "inferred from first-listed date"), ""),
        ai_titles=sum(bool(AI.search(r["title"])) for r in v), phd_titles=sum("phd" in r["title"].lower() for r in v), first_url=v[0]["url"], first_sha=v[0]["first_sha"]) for (c, k, y), v in sorted(G.items())])
    S = []
    for kind in ("intern", "new_grad"):
        for y in range(2024, 2028):
            v = [r for r in R if r["kind"] == kind and r["cycle"] == y]
            if not v: continue
            n = len(v); non = [r for r in v if "phd" not in r["title"].lower()]
            months = collections.Counter(r["first_listed"][:7] for r in v)
            S.append(dict(kind=kind, cycle=y, listings=n, companies=len({r["company"] for r in v}), ai_title_pct=round(100 * sum(bool(AI.search(r["title"])) for r in non) / len(non), 1),
                infra_title_pct=round(100 * sum(bool(INFRA.search(r["title"])) for r in non) / len(non), 1), no_sponsor_tag=sum(r["sponsorship_tag"] == "Does Not Offer Sponsorship" for r in v),
                offers_sponsor_tag=sum(r["sponsorship_tag"] == "Offers Sponsorship" for r in v), citizenship_tag=sum(r["sponsorship_tag"] == "U.S. Citizenship is Required" for r in v),
                first=min(r["first_listed"] for r in v), peak_months="; ".join(f"{m}:{c}" for m, c in months.most_common(3))))
    write("cycle_summary.csv", S)
    # same-company panel: only companies listed in every one of the four cycles, so that new companies entering the tracker do not move the shares
    P = []
    for kind in ("intern", "new_grad"):
        by = collections.defaultdict(set)
        for r in R:
            if r["kind"] == kind: by[r["company"].lower()].add(r["cycle"])
        keep = {c for c, v in by.items() if len(v) == 4}
        for y in range(2024, 2028):
            v = [r for r in R if r["kind"] == kind and r["cycle"] == y and r["company"].lower() in keep and "phd" not in r["title"].lower()]
            P.append(dict(kind=kind, cycle=y, panel_companies=len(keep), listings=len(v), ai_title_pct=round(100 * sum(bool(AI.search(r["title"])) for r in v) / len(v), 1),
                infra_title_pct=round(100 * sum(bool(INFRA.search(r["title"])) for r in v) / len(v), 1)))
    write("same_company_panel.csv", P)
    for r in P: print(r)
    for r in S: print(r)
if __name__ == "__main__": main()
