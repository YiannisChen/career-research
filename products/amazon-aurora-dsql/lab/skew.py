"""Write skew: at least one doctor must stay on call. Both try to leave at once."""
import threading

from psycopg2 import errors

from common import RR, SERIALIZABLE, connect, query, setup


def trial(name, level, variant):
    setup("""DROP TABLE IF EXISTS doctor, shift;
    CREATE TABLE doctor (name text PRIMARY KEY, shift_id int NOT NULL, on_call bool NOT NULL);
    INSERT INTO doctor VALUES ('alice', 1, true), ('bob', 1, true);
    CREATE TABLE shift (id int PRIMARY KEY, version int NOT NULL);
    INSERT INTO shift VALUES (1, 0);""")
    both_read = threading.Barrier(2)
    results = {}

    def leave(who):
        conn = connect(level)
        cur = conn.cursor()
        try:
            suffix = " FOR UPDATE" if variant == "for_update" else ""
            cur.execute("SELECT 1")  # fix the snapshot before either side does anything
            if variant == "for_update":
                both_read.wait()
            cur.execute("SELECT name FROM doctor WHERE shift_id = 1 AND on_call" + suffix)
            on_call = len(cur.fetchall())
            if variant != "for_update":  # FOR UPDATE blocks here in PostgreSQL, so no barrier
                both_read.wait()
            if on_call >= 2:
                if variant == "guard":  # make both transactions write one common row
                    cur.execute("UPDATE shift SET version = version + 1 WHERE id = 1")
                cur.execute("UPDATE doctor SET on_call = false WHERE name = %s", (who,))
                conn.commit()
                results[who] = "left"
            else:
                conn.rollback()
                results[who] = "refused"
        except errors.SerializationFailure:
            conn.rollback()
            results[who] = "40001"
        conn.close()

    threads = [threading.Thread(target=leave, args=(w,)) for w in ("alice", "bob")]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    remaining = query("SELECT count(*) FROM doctor WHERE on_call")[0][0]
    outcome = ", ".join(sorted(results.values()))
    print(f"{name:<22} results: {outcome:<16} still on call: {remaining}")


trial("repeatable read", RR, "plain")
trial("rr + FOR UPDATE", RR, "for_update")
trial("rr + guard row", RR, "guard")
trial("serializable (not DSQL)", SERIALIZABLE, "plain")
