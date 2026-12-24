"""A mini agent harness: one process per message, all conversation state in SQLite.

usage: python harness.py say <conversation> <user> "<message>"
       python harness.py trace <conversation>
       python harness.py deactivate <user>
The "model" is a deterministic word-overlap router, so every run is free and repeatable.
"""
import json
import os
import re
import sqlite3
import sys
import time

from plugins import PLUGINS, USERS

DB = os.environ.get("LAB_DB", "harness.db")
TTL = float(os.environ.get("LAB_CONFIRM_TTL", "900"))  # seconds a confirmation stays valid
TAU, MARGIN = 0.25, 0.05
STOP = set("i my me the a an to of on is do how what for please can you".split())


def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower())) - STOP


def visible(user):
    """Launch rules: which plugins this user may even see."""
    return {n: p for n, p in PLUGINS.items() if p.get("launch", lambda u: True)(user)}


def route(text, user, tau=TAU):
    """Return (decision, ranked). decision is a plugin name, "clarify" or "abstain"."""
    u = words(text)
    ranked = sorted(((max(len(u & words(e)) / len(u | words(e)) for e in p["examples"]) if u else 0.0, n)
                     for n, p in visible(user).items()), reverse=True)
    (best, name), (second, _) = ranked[0], ranked[1]
    if best < tau:
        return "abstain", ranked
    return ("clarify" if best - second < MARGIN else name), ranked


def connect():
    db = sqlite3.connect(DB, isolation_level=None)
    db.executescript("CREATE TABLE IF NOT EXISTS conv(id TEXT PRIMARY KEY, user TEXT, state TEXT);"
                     "CREATE TABLE IF NOT EXISTS events(conv TEXT, kind TEXT, data TEXT);"
                     "CREATE TABLE IF NOT EXISTS inactive(user TEXT PRIMARY KEY);")
    return db


def log(db, cid, kind, **data):
    db.execute("INSERT INTO events VALUES (?, ?, ?)", (cid, kind, json.dumps(data)))


def fill(state, text, inferred):
    """Fill slots from text. inferred=True is the triggering message; some slots must still be asked."""
    for name, _, resolve, infer in PLUGINS[state["plugin"]]["slots"]:
        if name not in state["slots"] and (infer or not inferred) and (name == state.get("asking") or inferred):
            value = resolve(text)
            if value:
                state["slots"][name] = value


def execute(db, cid, uid, plugin, slots):
    if db.execute("SELECT 1 FROM inactive WHERE user = ?", (uid,)).fetchone():  # re-check at execution time
        log(db, cid, "denied", reason="inactive user")
        return "Denied: your account is no longer active."
    if plugin not in visible(USERS[uid]):
        return "Denied: not available to you."
    try:
        result = PLUGINS[plugin]["run"](USERS[uid], slots)
    except PermissionError as e:
        log(db, cid, "denied", reason=str(e))
        return f"Denied: {e}"
    log(db, cid, "executed", plugin=plugin, slots=slots)
    return result


def advance(db, cid, uid, state):
    """Ask for the next missing slot, then confirm (writes) or run (reads). Returns (reply, state)."""
    plugin = PLUGINS[state["plugin"]]
    for name, question, _, _ in plugin["slots"]:
        if name not in state["slots"]:
            state["asking"] = name
            return question, state
    state.pop("asking", None)
    if plugin["write"]:
        state["confirm_at"] = time.time()
        shown = ", ".join(f"{k}={v}" for k, v in state["slots"].items())
        log(db, cid, "confirm_requested", plugin=state["plugin"], slots=state["slots"])
        return f"Confirm {state['plugin']} ({shown})? yes / no / field=value", state
    return execute(db, cid, uid, state["plugin"], state["slots"]), None


def on_pending(db, cid, uid, state, text):
    low = text.strip().lower()
    if low in ("no", "cancel"):
        log(db, cid, "cancelled", plugin=state["plugin"])
        return "Cancelled. Nothing was changed.", None
    if "confirm_at" in state:
        if low == "yes":
            if time.time() - state["confirm_at"] > TTL:
                reply, state = advance(db, cid, uid, state)
                return "That confirmation expired. " + reply, state
            return execute(db, cid, uid, state["plugin"], state["slots"]), None
        edit = re.fullmatch(r"(\w+)=(.+)", low)
        for name, _, resolve, _ in PLUGINS[state["plugin"]]["slots"]:
            if edit and edit[1] == name and resolve(edit[2]):
                state["slots"][name] = resolve(edit[2])
                return advance(db, cid, uid, state)  # changed arguments need a new consent
    if "asking" in state and len(words(text)) <= 3:  # a short reply is an answer, not a new request
        before = len(state["slots"])
        fill(state, text, inferred=False)
        if len(state["slots"]) > before:
            return advance(db, cid, uid, state)
    # A confident read-only question may interrupt; the pending task is kept.
    decision, _ = route(text, USERS[uid])
    if decision in PLUGINS and not PLUGINS[decision]["write"] and decision != state["plugin"]:
        side = {"plugin": decision, "slots": {}}
        fill(side, text, inferred=True)
        reply, _ = advance(db, cid, uid, side)
        return f"{reply}\n(still pending: {state['plugin']}; answer to continue or say cancel)", state
    if "confirm_at" in state:
        return "Please answer yes, no, or field=value.", state
    fill(state, text, inferred=False)
    return advance(db, cid, uid, state)


def say(cid, uid, text):
    db = connect()
    row = db.execute("SELECT user, state FROM conv WHERE id = ?", (cid,)).fetchone()
    if row and row[0] != uid:
        return "Denied: this conversation belongs to another user."
    state = json.loads(row[1]) if row and row[1] else None
    if state:
        reply, state = on_pending(db, cid, uid, state, text)
    else:
        decision, ranked = route(text, USERS[uid])
        log(db, cid, "routed", text=text, decision=decision, top=[[n, round(s, 2)] for s, n in ranked[:2]])
        if decision == "abstain":
            reply = "I can't help with that. I can open a ticket for a human instead."
        elif decision == "clarify":
            reply = f"Did you mean {ranked[0][1]} or {ranked[1][1]}? Please rephrase."
        else:
            state = {"plugin": decision, "slots": {}}
            fill(state, text, inferred=True)
            reply, state = advance(db, cid, uid, state)
    db.execute("INSERT OR REPLACE INTO conv VALUES (?, ?, ?)", (cid, uid, json.dumps(state) if state else None))
    return reply


if __name__ == "__main__":
    cmd, *args = sys.argv[1:]
    if cmd == "say":
        print(say(*args))
    elif cmd == "trace":
        for kind, data in connect().execute("SELECT kind, data FROM events WHERE conv = ?", args):
            print(f"{kind:18} {data}")
    elif cmd == "deactivate":
        connect().execute("INSERT OR IGNORE INTO inactive VALUES (?)", args)
        print(args[0], "deactivated")
