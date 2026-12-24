"""A rule-based "agent" served with the real AgentCore SDK. No model, no AWS account."""
import asyncio
import os
import signal
import sqlite3
import threading
import time

from bedrock_agentcore import BedrockAgentCoreApp

import ledger

app = BedrockAgentCoreApp()
HISTORY = {}   # in-process memory, keyed by session id
LAST_USER = {}  # deliberate bug: not keyed by session


def grant(user, ref):
    """The side effect. `ref` lets us ask the downstream later whether it happened."""
    ledger.connect().execute("INSERT INTO grants(ref, user) VALUES (?, ?)", (ref, user))


def grant_once(payload):
    """Idempotent wrapper: claim the key, then check the downstream before (re)doing the write."""
    key, user = payload["key"], payload["user"]
    db = ledger.connect()
    try:
        db.execute("INSERT INTO requests VALUES (?, 'pending')", (key,))
    except sqlite3.IntegrityError:
        status = db.execute("SELECT status FROM requests WHERE key = ?", (key,)).fetchone()[0]
        if status == "done":
            return {"status": "granted", "replayed": True}
        # pending: either another request is still working, or its process died.
        if time.time() - payload.get("first_sent", time.time()) < payload.get("lease", 5):
            return {"status": "in_progress"}
        if ledger.count("SELECT count(*) FROM grants WHERE ref = ?", (key,)):
            db.execute("UPDATE requests SET status = 'done' WHERE key = ?", (key,))
            return {"status": "granted", "reconciled": True}
    time.sleep(payload.get("before", 0))
    grant(user, key)
    if payload.get("crash"):  # die after the write, before recording it
        os.kill(os.getpid(), signal.SIGKILL)
    time.sleep(payload.get("after", 0))
    db.execute("UPDATE requests SET status = 'done' WHERE key = ?", (key,))
    return {"status": "granted"}


def batch(n):
    task = app.add_async_task("batch_grant")

    def work():
        for i in range(n):
            time.sleep(0.5)
            grant(f"user-{i}", f"batch-{i}")
        app.complete_async_task(task)

    threading.Thread(target=work, daemon=True).start()
    return {"status": "accepted", "items": n}


@app.entrypoint
def invoke(payload, context):
    action, sid = payload.get("action", "chat"), context.session_id
    if action == "chat":
        HISTORY.setdefault(sid, []).append(payload["text"])
        previous = LAST_USER.get("name")
        LAST_USER["name"] = payload.get("name")
        ledger.connect().execute("INSERT INTO turns VALUES (?, ?)", (sid, payload["text"]))
        return {
            "in_memory": HISTORY[sid],
            "external": [r[0] for r in ledger.connect().execute("SELECT text FROM turns WHERE session = ?", (sid,))],
            "previous_caller_seen": previous,
        }
    if action == "append_slow":  # read, wait for a "model call", write back
        old = list(HISTORY.get(sid, []))
        time.sleep(1)
        HISTORY[sid] = old + [payload["text"]]
        return {"in_memory": HISTORY[sid]}
    if action == "read":
        return {"in_memory": HISTORY.get(sid, [])}
    if action == "grant_naive":
        time.sleep(payload.get("before", 0))
        grant(payload["user"], payload["key"])
        time.sleep(payload.get("after", 0))
        return {"status": "granted"}
    if action == "grant_once":
        return grant_once(payload)
    if action == "batch":
        return batch(payload["n"])
    return {"error": "unknown action"}


if os.environ.get("LAB_ASYNC_BLOCKING"):
    @app.entrypoint
    async def invoke(payload):  # noqa: F811 - blocking call inside an async handler
        time.sleep(3)
        return {"ok": True}


if __name__ == "__main__":
    app.run(port=int(os.environ.get("LAB_PORT", "8100")))
