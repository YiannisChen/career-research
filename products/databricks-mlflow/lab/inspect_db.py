"""Look at what the server actually stored. usage: python inspect_db.py [path/to/mlflow.db]"""
import sqlite3
import sys

db = sqlite3.connect(f"file:{sys.argv[1] if len(sys.argv) > 1 else 'mlflow.db'}?mode=ro", uri=True)

print("tables:", [r[0] for r in db.execute(
    "select name from sqlite_master where type='table' and (name like 'trace%' or name in ('spans','assessments')) order by 1")])
for table in ("trace_info", "spans", "assessments"):
    print(f"{table}: {db.execute(f'select count(*) from {table}').fetchone()[0]} rows")

trace_id = db.execute("select request_id from trace_info order by timestamp_ms desc limit 1").fetchone()[0]
print("\nnewest trace", trace_id)
for name, kind, status, ms, size in db.execute(
        "select name, type, status, duration_ns/1e6, length(content) from spans "
        "where trace_id=? order by start_time_unix_nano", (trace_id,)):
    print(f"  {name:18} {kind or '-':10} {status:6} {ms or 0:7.2f} ms  {size} chars of JSON")
