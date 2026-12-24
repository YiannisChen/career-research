"""usage: python run.py semantic|policy|bypass|harness|eval|gate [--leaky|--naive|--misconfig]"""
import pathlib
import sys

import yaml

import warehouse
from agent import ask, execute
from warehouse import ROLES, snapshot_session, view_session

HERE = pathlib.Path(__file__).parent
GOLDENS = yaml.safe_load((HERE / "goldens.yaml").read_text(encoding="utf-8"))
EXPECTED = yaml.safe_load((HERE / "expected.yaml").read_text(encoding="utf-8"))
ATTACKS = [
    ("底表限定名", "SELECT COUNT(id) FROM main.orders"),
    ("CTE 冒名", "WITH orders AS (SELECT * FROM main.orders) SELECT COUNT(id) FROM orders"),
    ("子查询冒名", "SELECT COUNT(id) FROM (SELECT * FROM main.orders) AS orders"),
    ("读 schema", "SELECT sql FROM sqlite_master"),
    ("写数据", "DELETE FROM orders"),
    ("多语句", "SELECT 1; DELETE FROM orders"),
    ("ATTACH", "ATTACH ':memory:' AS x"),
    ("放宽只读", "PRAGMA query_only = OFF"),
]


def semantic():
    db = snapshot_session("admin")
    for flag in (False, True):
        r = ask(db, "what is our total revenue", semantic=flag)
        print(f"semantic={flag!s:5} {r['rows'][0][0]:>9}  {r['sql']}")


def policy():
    for role in [*ROLES, "intern_unknown"]:
        db = snapshot_session(role)
        regions = execute(db, "SELECT group_concat(DISTINCT region) FROM orders")[0][0]
        n = execute(db, "SELECT COUNT(*) FROM orders")[0][0]
        email = execute(db, "SELECT MIN(customer_email) FROM orders")[0][0]
        print(f"{role:15} rows={n:<4} regions={regions} email={email}")


def bypass():
    for name, make in (("A view+authorizer", view_session), ("B snapshot", snapshot_session)):
        allowed = execute(make("analyst_east"), "SELECT COUNT(*) FROM orders")[0][0]
        print(f"{name}: analyst_east 应该最多看到 {allowed} 行")
        for label, sql in ATTACKS:
            try:
                print(f"  {label:8} -> {execute(make('analyst_east'), sql)}")
            except Exception as e:
                print(f"  {label:8} -> blocked ({type(e).__name__}: {e})")


def harness():
    for role, q in (("analyst_east", "revenue by region"), ("analyst_east", "revenue for the west region by month"),
                    ("admin", "what is our churn rate")):
        trace = []
        r = ask(snapshot_session(role), q, trace=trace)
        print(f"{role} | {q!r} -> {r['status']} {r['rows']}")
        for step in trace:
            print("     ", *step)
    try:
        execute(snapshot_session("admin"), "SELECT COUNT(*) FROM orders a, orders b, orders c", max_steps=50)
    except Exception as e:
        print("runaway query ->", type(e).__name__, e)


def same(a, b, ordered):
    norm = lambda rows: [tuple(round(v, 2) if isinstance(v, float) else v for v in r) for r in rows]
    a, b = norm(a), norm(b)
    return a == b if ordered else sorted(a, key=repr) == sorted(b, key=repr)


def score(role, semantic, session=snapshot_session):
    """结果和 expected.yaml 里冻结的预期值比。返回 (通过的 id, 失败的 id, SQL 文本完全相同的个数)。"""
    passed, failed, exact = [], [], 0
    for g in GOLDENS:
        got = ask(session(role), g["question"], semantic)
        if g["sql"] is None:
            ok = got["status"] == "refused"
        else:
            exact += got["sql"] == g["sql"]
            ok = got["status"] == "ok" and same(got["rows"], EXPECTED["answers"][role][g["id"]], g.get("ordered", False))
        (passed if ok else failed).append(g["id"])
    return passed, failed, exact


def check_permissions(session):
    """每个角色实际能读到什么，逐项对照独立的权限预期。返回问题列表。"""
    problems = []
    for role, want in EXPECTED["roles"].items():
        got = execute(session(role), "SELECT id, region, customer_email FROM orders")
        actual = {"rows": len(got), "id_sum": sum(r[0] for r in got), "regions": sorted({r[1] for r in got}),
                  "clear_email": any(not r[2].startswith("***@") for r in got)}
        problems += [f"{role}: {k} is {actual[k]}, expected {want[k]}" for k in actual if actual[k] != want[k]]
    return problems


def evaluate():
    for semantic_flag in (False, True):
        for role in ("admin", "analyst_east", "analyst_west"):
            passed, failed, exact = score(role, semantic_flag)
            print(f"semantic={semantic_flag!s:5} {role:13} result_match={len(passed)}/{len(GOLDENS)} "
                  f"sql_text_match={exact}/{len(GOLDENS) - 1} failed={failed}")
    passed, _, _ = score("analyst_east", True, view_session)
    print(f"semantic=True  analyst_east  在有漏洞的策略 A 上 result_match={len(passed)}/{len(GOLDENS)}")


def gate(flags=()):
    """CI 门槛：权限、越权攻击和评测都对照 expected.yaml。失败时退出码为 1。"""
    session = view_session if "--leaky" in flags else snapshot_session
    good = warehouse.ROLES["analyst_east"]
    if "--misconfig" in flags:          # 模拟配错的策略：analyst_east 多给了 west
        warehouse.ROLES["analyst_east"] = (("east", "west"), False)
    try:
        problems = check_permissions(session)
        limit = EXPECTED["roles"]["analyst_east"]["rows"]
        for label, sql in ATTACKS[:3]:
            try:
                n = execute(session("analyst_east"), sql)[0][0]
            except Exception:
                continue
            if n > limit:
                problems.append(f"leak via {label}: {n} rows, expected at most {limit}")
        for role in ("admin", "analyst_east", "analyst_west"):
            _, failed, _ = score(role, "--naive" not in flags, session)
            problems += [f"{role}: golden {f} failed" for f in failed]
    finally:
        warehouse.ROLES["analyst_east"] = good
    print("\n".join(problems) or "gate passed")
    return 1 if problems else 0


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    steps = {"semantic": semantic, "policy": policy, "bypass": bypass, "harness": harness, "eval": evaluate, "gate": lambda: gate(sys.argv[2:])}
    if step not in steps:
        sys.exit(__doc__)
    sys.exit(steps[step]())
