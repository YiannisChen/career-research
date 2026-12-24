"""16 workers record 800 events. Compare one hot row, 16 shards, and append-only."""
import random
import threading
import time

from common import connect, query, run_tx, setup

WORKERS, PER_WORKER = 16, 50


def trial(name, shards, backoff=True):
    setup("""DROP TABLE IF EXISTS counter, event;
    CREATE TABLE counter (shard int PRIMARY KEY, n int NOT NULL);
    INSERT INTO counter SELECT g, 0 FROM generate_series(0, 15) g;
    CREATE TABLE event (id uuid PRIMARY KEY DEFAULT gen_random_uuid());""")
    retries = [0] * WORKERS
    failures = []

    def work(cur):
        if shards:
            cur.execute("UPDATE counter SET n = n + 1 WHERE shard = %s", (random.randrange(shards),))
        else:
            cur.execute("INSERT INTO event DEFAULT VALUES")
        cur.execute("SELECT pg_sleep(0.002)")  # other work inside the transaction

    def worker(i):
        conn = connect()
        try:
            for _ in range(PER_WORKER):
                retries[i] += run_tx(conn, work, attempts=2000, backoff=backoff)
        except Exception as e:
            failures.append(e)
        conn.close()

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(WORKERS)]
    start = time.monotonic()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.monotonic() - start
    sql = "SELECT sum(n) FROM counter" if shards else "SELECT count(*) FROM event"
    done = query(sql)[0][0]
    total = WORKERS * PER_WORKER
    aborted = sum(retries)
    print(f"{name:<22} committed {done}/{total}  40001: {aborted:>5}  "
          f"wasted {aborted / (aborted + done):>4.0%}  {done / elapsed:>6.0f} tx/s  failed workers {len(failures)}")


trial("one row, no backoff", 1, backoff=False)
trial("one row, backoff", 1)
trial("16 shards, backoff", 16)
trial("append-only (UUID)", 0)
