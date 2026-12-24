"""The commit succeeds but the response is lost. Does retrying charge twice?"""
import uuid

from psycopg2 import errors

from common import connect, query, run_tx, setup


class LostResponse(Exception):
    pass


def reset():
    setup("""DROP TABLE IF EXISTS account, ledger;
    CREATE TABLE account (id int PRIMARY KEY, balance int NOT NULL);
    INSERT INTO account VALUES (1, 100);
    CREATE TABLE ledger (request_id uuid PRIMARY KEY, amount int NOT NULL);""")


def naive(cur, request_id, amount):
    cur.execute("UPDATE account SET balance = balance - %s WHERE id = 1", (amount,))
    cur.execute("INSERT INTO ledger VALUES (%s, %s)", (str(uuid.uuid4()), amount))


def idempotent(cur, request_id, amount):
    cur.execute("SELECT amount FROM ledger WHERE request_id = %s", (request_id,))
    row = cur.fetchone()
    if row:
        if row[0] != amount:
            raise ValueError("same request_id, different parameters")
        return  # already applied: report success, change nothing
    cur.execute("INSERT INTO ledger VALUES (%s, %s)", (request_id, amount))
    cur.execute("UPDATE account SET balance = balance - %s WHERE id = 1", (amount,))


def call(conn, op, request_id, lose_response):
    run_tx(conn, lambda cur: op(cur, request_id, 30))
    if lose_response:
        raise LostResponse


for op in (naive, idempotent):
    reset()
    conn, request_id = connect(), str(uuid.uuid4())
    try:
        call(conn, op, request_id, lose_response=True)
    except LostResponse:
        call(conn, op, request_id, lose_response=False)  # client retries the same request
    balance = query("SELECT balance FROM account")[0][0]
    rows = query("SELECT count(*) FROM ledger")[0][0]
    print(f"{op.__name__:<11} balance {balance}  ledger rows {rows}")

# Two copies of one request in flight at the same moment.
reset()
a, b, request_id = connect(), connect(), str(uuid.uuid4())
ca, cb = a.cursor(), b.cursor()
for c in (ca, cb):
    c.execute("SELECT count(*) FROM ledger WHERE request_id = %s", (request_id,))
idempotent(ca, request_id, 30)
a.commit()
try:
    idempotent(cb, request_id, 30)  # b's snapshot is older than a's commit
    b.commit()
except (errors.UniqueViolation, errors.SerializationFailure) as e:
    print("concurrent duplicate rejected with SQLSTATE", e.pgcode)
    b.rollback()
    run_tx(b, lambda cur: idempotent(cur, request_id, 30))
print("after replay: balance", query("SELECT balance FROM account")[0][0])
