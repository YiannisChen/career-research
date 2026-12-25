"""Add one posting to the job tables without rerunning the snapshot scripts.

usage: python3 tools/add_job.py level=intern company="Amazon" title="SDE Intern" url=https://... [field=value ...]
level is intern or new-grad. Unfilled fields are Unknown. To close a posting, edit its status in the CSV.
"""
import csv, datetime, re, sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
TABLES = {"intern": ("jobs-intern.csv", "Intern"), "new-grad": ("jobs-new-grad.csv", "New Grad")}


def main(args):
    given = dict(a.split("=", 1) for a in args if "=" in a)
    level = given.pop("level", "")
    if level not in TABLES or not {"company", "title", "url"} <= set(given):
        raise SystemExit(__doc__)
    name, label = TABLES[level]
    path = DATA / name
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        columns, rows = reader.fieldnames, list(reader)
    unknown = set(given) - set(columns)
    if unknown:
        raise SystemExit(f"unknown fields: {', '.join(sorted(unknown))}; columns are {', '.join(columns)}")
    if any(r["url"] == given["url"] for r in rows):
        raise SystemExit("this url is already in the table")

    every = [r for _, (n, _) in TABLES.items() for r in csv.DictReader(open(DATA / n, newline="", encoding="utf-8"))]
    same = [r for r in every if r["company"] == given["company"] and re.match(r"JOB-(?!NG)[A-Z0-9]+-\d+$", r["job_id"])]
    if level == "new-grad":
        prefix = "JOB-NG-"
    else:
        prefix = same[0]["job_id"].rsplit("-", 1)[0] + "-" if same else f"JOB-{re.sub('[^A-Z]', '', given['company'].upper())[:5]}-"
    used = [int(r["job_id"][len(prefix):]) for r in every if re.fullmatch(re.escape(prefix) + r"\d+", r["job_id"])]
    row = {c: "Unknown" for c in columns}
    row.update(job_id=f"{prefix}{max(used, default=0) + 1:03d}", level=label, status="Open", role="General SWE",
               accessed=datetime.date.today().isoformat(), posted_src="manual", src="manual")
    if "level_check" in row:
        row["level_check"] = "真实入门级"
    row.update(given)
    with open(path, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, columns, lineterminator="\r\n" if b"\r\n" in path.read_bytes() else "\n").writerow(row)
    print(f"added {row['job_id']} to data/{name}; now run sh tools/verify.sh")


if __name__ == "__main__":
    main(sys.argv[1:])
