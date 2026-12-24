"""Recover historical job listings from monthly git snapshots of public trackers.

Usage: python3 tools/history/recover.py <dir with clones>
Clones (blobless is enough):
  git clone --filter=blob:none --no-checkout https://github.com/SimplifyJobs/New-Grad-Positions.git SimplifyJobs__New-Grad-Positions
  git clone --filter=blob:none --no-checkout https://github.com/SimplifyJobs/Summer2027-Internships.git SimplifyJobs__Summer2027-Internships
Output: data/raw/hist_<kind>.json (union by listing id, with first/last snapshot commit) and data/history/snapshots.csv (provenance).
"""
import csv, datetime as dt, json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
REPOS = {"new_grad": "SimplifyJobs__New-Grad-Positions", "intern": "SimplifyJobs__Summer2027-Internships"}
PATH = ".github/scripts/listings.json"
def git(d, *a): return subprocess.run(["git", "-C", str(d), *a], capture_output=True, check=True).stdout.decode("utf8", "replace")
def months():
    y, m = 2023, 9
    while (y, m) <= (2027, 1):
        yield f"{y}-{m:02d}-01"; m += 1
        if m == 13: y, m = y + 1, 1
def main(base):
    (ROOT / "data" / "history").mkdir(exist_ok=True)
    prov = []
    for kind, name in REPOS.items():
        d = Path(base) / name; union = {}; done = set()
        for cut in months():
            sha = git(d, "rev-list", "-1", f"--before={cut}T00:00:00Z", "origin/HEAD", "--", PATH).strip()
            if not sha or sha in done: continue
            done.add(sha); day = git(d, "log", "-1", "--format=%cs", sha).strip()
            try: rows = json.loads(git(d, "show", f"{sha}:{PATH}"))
            except (ValueError, subprocess.CalledProcessError) as e:
                prov.append([kind, name, sha, day, "unreadable: " + type(e).__name__, ""]); continue
            new = 0
            for x in rows:
                k = x.get("id") or x.get("url")
                if k not in union: new += 1; union[k] = dict(x, first_sha=sha, first_snapshot=day, ever_active=False)
                else: union[k].update({a: b for a, b in x.items() if b not in (None, "", [])})
                union[k]["last_sha"] = sha; union[k]["last_snapshot"] = day
                union[k]["ever_active"] |= bool(x.get("active"))
            prov.append([kind, name, sha, day, len(rows), new]); print(kind, day, sha[:9], len(rows), new, flush=True)
        (ROOT / "data" / "raw" / f"hist_{kind}.json").write_text(json.dumps(list(union.values()), ensure_ascii=False))
        print(kind, "union", len(union))
    with open(ROOT / "data" / "history" / "snapshots.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["kind", "repo", "commit_sha", "commit_date", "listings", "new_ids"]); w.writerows(prov)
if __name__ == "__main__": main(sys.argv[1])
