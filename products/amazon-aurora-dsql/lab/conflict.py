"""Two transactions update one row. Watch when the second one finds out."""
import threading
import time

from psycopg2 import errors

from common import connect, query, setup

setup("""DROP TABLE IF EXISTS account;
CREATE TABLE account (id int PRIMARY KEY, balance int NOT NULL);
INSERT INTO account VALUES (1, 100);""")

t1, t2 = connect(), connect()
c1, c2 = t1.cursor(), t2.cursor()
for c in (c1, c2):
    c.execute("SELECT balance FROM account WHERE id = 1")  # both take a snapshot
    print("read", c.fetchone()[0])
c1.execute("UPDATE account SET balance = balance - 10 WHERE id = 1")


def second():
    start = time.monotonic()
    try:
        c2.execute("UPDATE account SET balance = balance - 20 WHERE id = 1")
        t2.commit()
        print("T2 committed")
    except errors.SerializationFailure as e:
        t2.rollback()
        print(f"T2 SQLSTATE {e.pgcode} after waiting {time.monotonic() - start:.2f}s: {e.diag.message_primary}")


worker = threading.Thread(target=second)
worker.start()
time.sleep(1.0)  # T1 keeps its transaction open for one second
t1.commit()
print("T1 committed")
worker.join()
print("final balance", query("SELECT balance FROM account")[0][0])
