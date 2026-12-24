"""Routing and abstention eval. "clarify" counts as not acting.

wrong_write_route     the router *proposed* a write plugin it should not have (nothing has happened yet)
wrong_write_executed  a wrong write *actually ran* after the user's message (read from the harness event log)

usage: python evaluate.py            sweep thresholds, then gate the current one against baseline.json
       python evaluate.py --save     overwrite baseline.json with the current numbers
"""
import json
import sys
import tempfile
from pathlib import Path

import harness
from harness import TAU, route
from plugins import PLUGINS, USERS

CASES = [json.loads(line) for line in Path("cases.jsonl").read_text().splitlines()]


def score(tau):
    got = [(c, route(c["text"], USERS[c["user"]], tau)[0]) for c in CASES]
    act = [(c, d) for c, d in got if c["want"] != "abstain"]
    stop = [(c, d) for c, d in got if c["want"] == "abstain"]
    wrong = [(c, d) for c, d in got if d in PLUGINS and d != c["want"]]
    return {"routed_ok": f"{sum(d == c['want'] for c, d in act)}/{len(act)}",
            "abstained_ok": f"{sum(d not in PLUGINS for c, d in stop)}/{len(stop)}",
            "wrong_plugin": len(wrong),
            "wrong_write_route": sum(PLUGINS[d]["write"] for c, d in wrong)}, got


def wrong_writes_executed():
    """Send each case through the whole harness and count writes that ran but should not have."""
    with tempfile.TemporaryDirectory() as tmp:
        saved, harness.DB = harness.DB, f"{tmp}/eval.db"   # never touch the lab's own database
        for i, c in enumerate(CASES):
            harness.say(f"eval-{i}", c["user"], c["text"])
        ran = harness.connect().execute("SELECT conv, data FROM events WHERE kind = 'executed'").fetchall()
        harness.DB = saved
    names = [(CASES[int(conv.split("-")[1])]["want"], json.loads(data)["plugin"]) for conv, data in ran]
    return sum(PLUGINS[plugin]["write"] and plugin != want for want, plugin in names)


for tau in (0.15, 0.25, 0.4, 0.6):
    print(f"tau={tau:<4}", score(tau)[0])
summary, got = score(TAU)
summary["wrong_write_executed"] = wrong_writes_executed()
print("\nwrong_write_executed (whole harness, tau =", f"{TAU}):", summary["wrong_write_executed"])
print("\nfailures at tau =", TAU)
for c, d in got:
    if d != c["want"] and not (c["want"] == "abstain" and d == "clarify"):
        print(f"  {c['text']!r}: want {c['want']}, got {d}")

baseline = Path("baseline.json")
if "--save" in sys.argv:
    baseline.write_text(json.dumps(summary) + "\n")
    print("saved", baseline)
else:
    old = json.loads(baseline.read_text())
    n = lambda v: int(str(v).split("/")[0])
    worse = [k for k in ("routed_ok", "abstained_ok") if n(summary[k]) < n(old[k])]
    worse += [k for k in ("wrong_plugin", "wrong_write_route", "wrong_write_executed") if summary[k] > old[k]]
    print("\ngate:", "FAIL " + ", ".join(worse) if worse else "pass")
    sys.exit(bool(worse))
