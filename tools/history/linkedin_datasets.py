"""Historical JD text from two public MIT-licensed LinkedIn scrapes on Hugging Face.

Usage: python3 -I tools/history/linkedin_datasets.py <dir with ln2023.csv and ln2024.csv>
  ln2023.csv = xanderios/linkedin-job-postings (rev 99206394a348) job_postings.csv
  ln2024.csv = datastax/linkedin_job_listings  (rev cb54240684b6) postings.csv
Third-party scrapes of LinkedIn, not employer records. Writes counts and per-posting flags only, never the JD text.
"""
import collections, csv, datetime as dt, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "data" / "history"
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "new_grad"), str(ROOT / "tools" / "history")]
import build as B, analyze as A
import level as LV
J = B.J
csv.field_size_limit(10 ** 8)
ENTRY = re.compile(r"new.?grad|university grad|college grad|early.?career|entry.level|\bjunior\b|\bgraduate\b|engineer (I|1)\b|developer (I|1)\b|associate (software|member)", re.I)
def main(base):
    seen, rows, total = set(), [], collections.Counter()
    for name, fn in (("2023", "ln2023.csv"), ("2024", "ln2024.csv")):
        with open(Path(base) / fn, newline="", encoding="utf8", errors="replace") as f:
            for x in csv.DictReader(f):
                if x["job_id"] in seen: continue
                seen.add(x["job_id"])
                t = x["title"] or ""; d = x["description"] or ""; lvl = x.get("formatted_experience_level") or ""
                loc = x.get("location") or ""
                if not A.SWE.search(t) or A.NOT.search(t) or len(d) < 700 or re.search(r"remote\W*(india|europe)|India\b|Canada|United Kingdom", loc): continue
                intern = bool(re.search(r"\bintern(ship)?\b|co-?op", t, re.I)); body = J.job_text(J.clean(d))[0]; lc, y = LV.classify(t, J.clean(d))
                if not (intern or ((ENTRY.search(t) or lvl == "Entry level") and lc == LV.ENTRY)): continue
                ts = x.get("original_listed_time") or x.get("listed_time") or "0"
                day = dt.datetime.fromtimestamp(float(ts) / 1000, dt.timezone.utc).date().isoformat() if float(ts) else ""
                co = (x.get("company_name") or "").strip()
                tgt = next((k for k, p in A.TARGETS.items() if p.search(co)), "")
                s, _ = J.spon(J.clean(d))
                if re.search(r"(not|unable to) (able to )?(provide|offer|sponsor)[^.]{0,40}(sponsor|visa)|no (visa )?sponsorship|without (the need for )?(visa )?sponsorship", d, re.I): s = "不提供"
                g = re.search(r"(?:graduat\w+|conferral)[^.•\n]{0,70}?20\d\d(?:[^.•\n]{0,30}?20\d\d)?", re.sub(r"\s+", " ", d), re.I)
                rows.append(dict(dataset=name, job_id=x["job_id"], listed=day, company_id=x.get("company_id", ""), target=tgt, kind="intern" if intern else "new_grad", title=t[:120],
                    sponsorship=s if s in ("不提供", "限美国公民 / 美国人身份 / 许可") else ("提供" if "提供" == s else "Unknown"), min_years=y,
                    graduation_phrase=g[0][:150] if g else "", url=(x.get("job_posting_url") or "").split("?")[0],
                    **{k: int(bool(p.search(body))) for k, p in B.CAP.items()}))
        total[name] = len(seen)
    with open(OUT / "linkedin_2023_2024_entry.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(sorted(rows, key=lambda r: (r["listed"], r["job_id"])))
    print("scanned", dict(total), "entry SWE rows", len(rows), collections.Counter((r["dataset"], r["kind"]) for r in rows))
    print("listed months", sorted(collections.Counter(r["listed"][:7] for r in rows).items()))
    print("targets", collections.Counter((r["target"], r["kind"]) for r in rows if r["target"]).most_common())
    for k in ("new_grad", "intern"):
        v = [r for r in rows if r["kind"] == k]
        print(k, len(v), {c: round(100 * sum(r[c] for r in v) / len(v)) for c in B.CAP}, collections.Counter(r["sponsorship"] for r in v))
if __name__ == "__main__": main(sys.argv[1])
