"""A toy commit-time adjudicator: no locks, buffered writes, check at COMMIT.

Standard library only. It models the idea described for Aurora DSQL, not its code:
one process, one adjudicator, a list as the journal, no clocks, no durability.
"""


class Conflict(Exception):
    pass


class Database:
    def __init__(self, rows):
        self.ts = 0
        self.versions = {k: [(0, v)] for k, v in rows.items()}  # MVCC storage
        self.journal = []

    def begin(self, check_reads=False):
        return Tx(self, self.ts, check_reads)

    def read(self, key, ts):
        return [v for t, v in self.versions[key] if t <= ts][-1]

    def commit(self, tx):
        checked = set(tx.writes) | tx.for_update | (tx.reads if tx.check_reads else set())
        for key in checked:  # adjudication: did anyone commit this key after my snapshot?
            if tx.writes and self.versions[key][-1][0] > tx.start:
                raise Conflict(f"{key} changed after snapshot {tx.start}")
        if not tx.writes:
            return  # read-only: nothing to order or persist
        # FOR UPDATE rows are adjudicated as writes: record them with an unchanged value.
        writes = {k: self.versions[k][-1][1] for k in tx.for_update} | tx.writes
        self.ts += 1
        self.journal.append((self.ts, writes))  # committed once it is here
        for key, value in writes.items():  # storage applies the journal
            self.versions[key].append((self.ts, value))


class Tx:
    def __init__(self, db, start, check_reads):
        self.db, self.start, self.check_reads = db, start, check_reads
        self.reads, self.writes, self.for_update = set(), {}, set()

    def get(self, key, for_update=False):
        self.reads.add(key)
        if for_update:
            self.for_update.add(key)
        return self.writes.get(key, self.db.read(key, self.start))

    def put(self, key, value):
        self.writes[key] = value  # buffered locally, nobody else can see it


def finish(label, tx):
    try:
        tx.db.commit(tx)
        print(f"  {label} committed")
    except Conflict as e:
        print(f"  {label} aborted: {e}")


print("same row (write-write):")
db = Database({"balance": 100})
a, b = db.begin(), db.begin()
a.put("balance", a.get("balance") - 10)
b.put("balance", b.get("balance") - 20)  # does not block
finish("B (commits first)", b)
finish("A", a)
print("  balance:", db.read("balance", db.ts))

for name, check_reads, for_update in (
    ("snapshot isolation", False, False),
    ("SI + FOR UPDATE", False, True),
    ("read-set check (serializable-like)", True, False),
):
    print(f"write skew, {name}:")
    db = Database({"alice": True, "bob": True})
    txs = {who: db.begin(check_reads) for who in ("alice", "bob")}
    for who, tx in txs.items():
        if sum(tx.get(k, for_update) for k in ("alice", "bob")) >= 2:
            tx.put(who, False)
    for who, tx in txs.items():
        finish(who, tx)
    print("  still on call:", sum(db.read(k, db.ts) for k in ("alice", "bob")))
