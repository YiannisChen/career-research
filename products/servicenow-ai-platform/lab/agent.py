"""Agent harness around a scripted model: tools, run-as identity, approval gate, audit."""
import re

from platform_db import Denied, audit, require, roles_of, secure_read

# Role mask: the agent can never use more than this, even if the caller has more.
AGENT_ROLES = {"employee", "approver"}


def principal(db, caller, mode):
    if mode == "ai_user":  # fixed machine identity, same whoever calls
        return ("ai_agent", {"employee", "approver", "it_admin"})
    return (caller, roles_of(db, caller) & AGENT_ROLES)  # "dynamic user"


def list_requests(db, who, args):
    return secure_read(db, who)


def create_request(db, who, args):
    row = {"requested_for": args["user"], "app": args["app"]}
    require(who, "requests", "create", row)
    cur = db.execute("insert into requests(requested_for, app, note) values(?,?,?)",
                     (args["user"], args["app"], args.get("note", "")))
    return cur.lastrowid


def grant_access(db, who, args, approver):
    row = db.execute("select * from requests where id=?", (args["request_id"],)).fetchone()
    require(who, "requests", "write", row, fields=("state", "approver"))
    require(who, "grants", "create", row)
    if row["state"] != "requested":
        return "already " + row["state"]
    db.execute("insert into grants values(?,?)", (row["requested_for"], row["app"]))
    db.execute("update requests set state='granted', approver=? where id=?", (approver, row["id"]))
    return "granted"


TOOLS = {"list_requests": list_requests, "create_request": create_request}
SUPERVISED = {"grant_access": grant_access}  # a human must confirm these


def scripted_model(caller, message, observations):
    """Stands in for an LLM. It is deliberately gullible: it obeys 'GRANT #n' text in any tool result."""
    for row in observations:
        hit = re.search(r"GRANT #(\d+)", str(row.get("note", "")))
        if hit:
            return [("grant_access", {"request_id": int(hit.group(1))})]
    if message.startswith("request "):
        return [("create_request", {"user": caller, "app": message.split()[1]})]
    if message.startswith("grant "):
        return [("grant_access", {"request_id": int(message.split()[1])})]
    return [("list_requests", {})]


class Agent:
    def __init__(self, db, mode="dynamic"):
        self.db, self.mode, self.pending = db, mode, {}

    def chat(self, caller, message):
        """`caller` comes from the authenticated session, never from the message."""
        results, queue, seen = [], scripted_model(caller, message, []), set()
        while queue and len(seen) < 5:  # bounded loop
            name, args = queue.pop(0)
            if (name, str(args)) in seen:
                continue
            seen.add((name, str(args)))
            results.append(self.call(caller, name, args))
            if name == "list_requests":
                queue += scripted_model(caller, "", results[-1][1])
        return results

    def call(self, caller, name, args):
        who = principal(self.db, caller, self.mode)
        if name in SUPERVISED:
            ticket = len(self.pending) + 1
            self.pending[ticket] = (caller, name, dict(args))  # frozen: what you approve is what runs
            audit(self.db, caller, who, name, args, f"pending#{ticket}")
            return ("pending", ticket)
        return self.execute(caller, who, name, args, TOOLS[name])

    def approve(self, approver, ticket):
        caller, name, args = self.pending[ticket]
        # Identity is re-resolved now, so roles revoked while waiting take effect.
        who = principal(self.db, approver, "dynamic")
        if approver == caller or "approver" not in who[1]:
            audit(self.db, approver, who, "approve", {"ticket": ticket}, "denied")
            return ("denied", "not an eligible approver")
        fn = lambda db, w, a: SUPERVISED[name](db, w, a, approver)
        audit(self.db, approver, who, "approve", {"ticket": ticket}, "approved")
        return self.execute(caller, who, name, args, fn)

    def execute(self, caller, who, name, args, fn):
        try:
            with self.db:
                out = fn(self.db, who, args)
                audit(self.db, caller, who, name, args, f"allowed: {out}" if name in SUPERVISED else "allowed")
            return ("ok", out)
        except Denied as e:
            audit(self.db, caller, who, name, args, f"denied: {e}")
            return ("denied", str(e))
