"""Intern / New Grad / Experienced comparison with one lexicon.

(1) Same-company sample: companies that have all three levels on the public boards collected the same day (data/raw/board_*.json), max 8 postings per company and level.
(2) Full New Grad set (data/raw/ng_dedup.json, entry-level only).
"""
import collections, csv, json, re, sys
from pathlib import Path
T = Path(__file__).resolve().parent; sys.path.insert(0, str(T)); import build as B
J = B.J
TECH = re.compile(r"software (engineer|developer|development engineer)|backend|full.?stack|machine learning engineer|\bAI engineer|infrastructure engineer|member of technical staff", re.I)
OFF = re.compile(r"manager|director|sales|solution|support|forward deploy|hardware|recruit|program|\bintern|staff\+|principal|distinguished", re.I)
def level(t):
    if re.search(r"\bintern(ship)?\b|co-?op", t, re.I) and re.search(r"software|engineer|machine learning|\bAI\b", t, re.I) and not re.search("phd|sales|product manag|design|hardware|mechanical|electrical", t, re.I): return "Intern"
    if B.NONUS.search(t): return None
    if re.search(r"new.?grad|university grad|early.?career|entry.level|\bgraduate 20|20\d\d grads?\b", t, re.I) and TECH.search(t) and not re.search("phd|intern|forward deploy", t, re.I): return "New Grad"
    if re.search(r"\bsenior\b|\bsr\b|\bstaff\b", t, re.I) and TECH.search(t) and not OFF.search(t): return "Experienced"
def stats(docs):
    n = len(docs); c = collections.Counter(); s = collections.Counter()
    for t in docs:
        body = J.job_text(J.clean(t))[0]
        c.update(k for k, p in B.CAP.items() if p.search(body)); s.update(k for k, p in J.SK.items() if p.search(body))
    return n, c, s
def main():
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for f in sorted((B.RAW).glob("board_*.json")):
        for j in json.loads(f.read_text()):
            lv = level(j["title"])
            if lv and B.US.search(j["loc"]) and len(j["text"]) > 700: by[j["company"]][lv].append(j["text"])
    for j in B.collect():
        if j["company"] == "Amazon": by["Amazon"]["New Grad"].append(j["text"])
    both = {c: v for c, v in by.items() if v.get("New Grad") and v.get("Experienced") and v.get("Intern")}
    res = {}
    for lv in ("Intern", "New Grad", "Experienced"):
        res[lv] = stats([t for v in both.values() for t in v[lv][:8]])
    rows = list(csv.DictReader(open(B.D / "jobs-new-grad.csv"))); ok = {r["url"] for r in rows if r["level_check"] == "真实入门级"}
    res["All New Grad (entry only)"] = stats([j["text"] for j in B.collect() if j["url"] in ok])
    with open(B.D / "new-grad" / "level_comparison.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["kind", "item", *[f"{k} (n={v[0]})" for k, v in res.items()]])
        for kind, idx, keys in (("capability", 1, B.CAP), ("skill", 2, J.SK)):
            for k in keys: w.writerow([kind, k, *[round(100 * v[idx][k] / max(v[0], 1)) for v in res.values()]])
    print("companies", len(both), sorted(both))
    print(open(B.D / "new-grad" / "level_comparison.csv").read())
if __name__ == "__main__": main()
