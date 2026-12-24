"""Per-JD signals from the recovered texts (data/raw/hist_jd.json). Writes data/history/jd_signals.csv and capability_by_cycle.csv.
Full texts stay local; only flags and one short graduation-window phrase per posting are written."""
import collections, csv, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "data" / "history"
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "new_grad")]
import build as B
J = B.J
GRAD = re.compile(r"(?:graduat\w+|degree conferral date|conferral)[^.•\n]{0,70}?20\d\d(?:[^.•\n]{0,30}?20\d\d)?(?: (?:or|and) (?:later|earlier|beyond))?", re.I)
def main():
    rows = []
    for r in json.loads((ROOT / "data" / "raw" / "hist_jd.json").read_text()):
        if r["status"] != "full": continue
        t = J.clean(r["text"]); body = J.job_text(t)[0]; flat = re.sub(r"\s+", " ", t)
        g = GRAD.search(flat); s, q = J.spon(t)
        if re.search(r"not eligible for (employment.based |visa )?sponsorship|no sponsorship (is )?(offered|available)", t, re.I): s = "不提供"
        elif s in ("仅提及出口管制", "提及工作许可"): s = "Unknown"
        rows.append(dict(company=r["company"], kind=r["kind"], cycle=r["cycle"], title=r["page_title"] or r["listed_title"], url=r["url"], method=r["method"], chars=r["chars"],
            graduation_phrase=g[0][:150] if g else "", sponsorship=s, min_years=B.years(body),
            entry_level=int(B.years(body) < 2 and s not in ("限美国公民 / 美国人身份 / 许可",) and not re.search(r"\b(II|III|Senior)\b", r["page_title"] or "")), **{k: int(bool(p.search(body))) for k, p in B.CAP.items()}))
    rows.sort(key=lambda r: (r["company"], r["kind"], r["cycle"], r["url"]))
    with open(OUT / "jd_signals.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    G = collections.defaultdict(list)
    for r in rows: G[(r["company"], r["kind"], r["cycle"])].append(r)
    with open(OUT / "capability_by_cycle.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["company", "kind", "cycle", "jds", *[k + " %" for k in B.CAP]])
        for k, v in sorted(G.items()): w.writerow([*k, len(v), *[round(100 * sum(r[c] for r in v) / len(v)) for c in B.CAP]])
    print(len(rows), collections.Counter(r["sponsorship"] for r in rows), "with grad phrase", sum(bool(r["graduation_phrase"]) for r in rows), "min_years>=2", sum(r["min_years"] >= 2 for r in rows))
    for r in rows:
        if r["min_years"] >= 2: print(r["company"], r["kind"], r["min_years"], r["title"][:60])
    seen = set()
    for r in rows:
        k = (r["company"], r["kind"], r["cycle"], r["graduation_phrase"])
        if r["graduation_phrase"] and k not in seen: seen.add(k); print(r["company"], r["kind"], r["cycle"], "|", r["graduation_phrase"])
if __name__ == "__main__": main()
