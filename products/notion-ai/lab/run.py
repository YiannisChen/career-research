"""usage: python3 run.py tree|revoke|starve|edit|agent|eval|fuzz"""
import random, sys

from wiki import answer, demo

SALARY = "what is the engineer salary band"
REORG = "where does the support team move"


def show(w, who, q, *strategies):
    for name in strategies:
        hits = getattr(w, name)(who, q)
        print(f"  {name:11} {who}: pages={[p for _, p, _ in hits]} -> {answer(hits, q)[1]}")


def tree():
    w = demo()
    for (page,) in w.q("SELECT id FROM page"):
        print(f"  {page:9} readers={sorted(w.readers(page))}")


def revoke():
    w = demo()
    print("before revoke");                 show(w, "ana", SALARY, "index_acl")
    w.revoke("hr", "ana")
    print("revoked, indexer not run yet");  show(w, "ana", SALARY, "index_acl", "live")
    w.sync(cascade=False)
    print("indexed changed page only");     show(w, "ana", SALARY, "index_acl")
    w.q("INSERT INTO outbox VALUES('hr')"); w.sync()
    print("indexed changed subtree");       show(w, "ana", SALARY, "index_acl", "live")
    w.q("DELETE FROM member WHERE grp='hr' AND user='bo'")
    print("bo removed from group, indexer not run"); show(w, "bo", REORG, "index_acl")


def starve():
    w = demo()
    print("cy may read faq but not salary; only the best k=1 is wanted")
    for name in ["post_filter", "live"]:
        print(f"  {name:11} pages={[p for _, p, _ in getattr(w, name)('cy', SALARY, k=1)]}")


def edit():
    w = demo()
    w.edit("handbook", "Vacation policy: employees get 25 vacation days per year.")
    print("page edited, indexer not run yet")
    show(w, "cy", "how many vacation days do employees get",
         "index_acl", "post_filter", "live")


def agent():
    """A shared agent with its own page access, triggered by someone with less."""
    w = demo()
    w.q("INSERT INTO grant_ VALUES('hr','helpbot')")
    w.q("INSERT INTO grant_ VALUES('home','helpbot')")
    w.q("INSERT INTO outbox VALUES('home')"); w.q("INSERT INTO outbox VALUES('hr')"); w.sync()
    print("agent's own access; cy asks");  show(w, "helpbot", REORG, "live")
    hits = [h for h in w.live("helpbot", REORG, k=10) if w.can_read("cy", h[1])][:2]
    print(f"agent ∩ invoker; cy asks\n  intersect   pages={[p for _, p, _ in hits]} -> {answer(hits, REORG)[1]}")


# (user, question, expected page; None means the right behaviour is to abstain)
CASES = [
    ("ana", SALARY, "salary"), ("bo", REORG, "reorg"), ("cy", SALARY, None), ("cy", REORG, None),
    ("ana", "how many vacation days do employees get", "handbook"),
    ("cy", "when to submit travel expense receipts", "expenses"),
    ("cy", "who handles salary band questions", "faq"), ("bo", "what is the parking policy", None),
    ("ana", "what is the dental plan", None),
]


def evaluate():
    """Score every strategy after HR removes ana but before the indexer runs."""
    for name in ["index_acl", "post_filter", "live"]:
        w = demo()
        w.revoke("hr", "ana")
        cases = [(u, q, None if u == "ana" and e == "salary" else e) for u, q, e in CASES]
        right = abstain_ok = wrong_abstain = leaks = 0
        for user, q, expected in cases:
            hits = getattr(w, name)(user, q)
            got, _ = answer(hits, q)
            right += expected is not None and got == expected
            abstain_ok += expected is None and got is None
            wrong_abstain += expected is not None and got is None
            leaks += any(not w.can_read(user, p) for _, p, _ in hits)
            if got != expected:
                print(f"    miss [{name}] {user}: {q!r} expected={expected} got={got}")
        n_ans = sum(e is not None for _, _, e in cases)
        print(f"  {name:11} answered_right={right}/{n_ans} abstain_right={abstain_ok}/{len(cases) - n_ans} "
              f"wrong_abstain={wrong_abstain} cases_with_leaked_context={leaks}")


def fuzz(steps=2000, seed=1):
    """Random grants, revokes and lagging (sometimes partial) syncs; check every retrieved page."""
    for name in ["index_acl", "post_filter", "live"]:
        rng, w, leaks, checked = random.Random(seed), demo(), 0, 0
        for _ in range(steps):
            op, user = rng.randrange(5), rng.choice(["ana", "bo", "cy"])
            if op == 0:
                w.revoke("hr", user)
            elif op == 1:
                w.q("INSERT OR IGNORE INTO grant_ VALUES('hr',?)", user)
                w.q("INSERT INTO outbox VALUES('hr')")
            elif op == 2:
                w.sync(cascade=rng.random() < 0.5)
            else:
                for _, page, _ in getattr(w, name)(user, rng.choice([SALARY, REORG])):
                    checked += 1
                    leaks += not w.can_read(user, page)
        print(f"  {name:11} retrieved={checked} unauthorized={leaks}")


if __name__ == "__main__":
    cmds = {"tree": tree, "revoke": revoke, "starve": starve, "edit": edit, "agent": agent,
            "eval": evaluate, "fuzz": fuzz}
    cmds[sys.argv[1] if len(sys.argv) > 1 else "tree"]()
