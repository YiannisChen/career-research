"""A tiny "platform": tables, roles and table/field ACLs, enforced outside the agent."""
import json
import sqlite3

SCHEMA = """
create table users(id text primary key, roles text);
create table requests(id integer primary key, requested_for text, app text,
  note text, state text default 'requested', approver text);
create table grants(user_id text, app text, unique(user_id, app));
create table audit(seq integer primary key, actor text, run_as text, roles text,
  action text, detail text, decision text);
create trigger audit_no_update before update on audit begin select raise(abort, 'append only'); end;
create trigger audit_no_delete before delete on audit begin select raise(abort, 'append only'); end;
"""
USERS = {"alice": ["employee"], "bob": ["employee"], "carol": ["employee", "approver"],
         "admin": ["employee", "approver", "it_admin"]}

# (table, field or None for the table itself, operation) -> [(role, row condition)]
own = lambda user, row: row["requested_for"] == user
any_row = lambda user, row: True
others = lambda user, row: row["requested_for"] != user
ACL = {
    ("requests", None, "read"): [("employee", own), ("approver", any_row)],
    ("requests", None, "create"): [("employee", own)],
    ("requests", None, "write"): [("approver", others), ("it_admin", any_row)],
    ("requests", "note", "read"): [("employee", own), ("it_admin", any_row)],
    ("requests", "state", "write"): [("approver", others), ("it_admin", any_row)],
    ("requests", "approver", "write"): [("approver", others), ("it_admin", any_row)],
    ("grants", None, "create"): [("it_admin", any_row), ("approver", others)],
}


class Denied(Exception):
    pass


def connect():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.executemany("insert into users values(?,?)", [(u, json.dumps(r)) for u, r in USERS.items()])
    return db


def roles_of(db, user):
    row = db.execute("select roles from users where id=?", (user,)).fetchone()
    return set(json.loads(row["roles"])) if row else set()


def allowed(principal, table, field, op, row):
    """Default deny. `principal` is (user id, effective roles)."""
    user, roles = principal
    return any(role in roles and cond(user, row) for role, cond in ACL.get((table, field, op), []))


def require(principal, table, op, row, fields=()):
    """The table rule must pass, and so must every field rule that exists."""
    if not allowed(principal, table, None, op, row):
        raise Denied(f"{table}.{op}")
    for f in fields:
        if (table, f, op) in ACL and not allowed(principal, table, f, op, row):
            raise Denied(f"{table}.{f}.{op}")


def secure_read(db, principal):
    """Like GlideRecordSecure: drop unreadable rows, then unreadable fields."""
    rows = []
    for row in db.execute("select * from requests order by id"):
        if allowed(principal, "requests", None, "read", row):
            rows.append({k: row[k] for k in row.keys()
                         if ("requests", k, "read") not in ACL
                         or allowed(principal, "requests", k, "read", row)})
    return rows


def audit(db, actor, principal, action, detail, decision):
    db.execute("insert into audit(actor, run_as, roles, action, detail, decision) values(?,?,?,?,?,?)",
               (actor, principal[0], ",".join(sorted(principal[1])), action,
                json.dumps(detail, sort_keys=True), decision))
