"""合成数据和两种权限实现。策略在数据层执行，SQL 生成器看不到、也改不了它。"""
import random
import sqlite3

COLUMNS = "id, order_date, region, category, amount, status, customer_email"
# 角色 -> (可见区域, 能否看明文 email)。不认识的角色得到空集合（fail closed）。
ROLES = {
    "analyst_east": (("east",), False),
    "analyst_west": (("west",), False),
    "finance": (("east", "west", "north"), False),
    "admin": (("east", "west", "north"), True),
}


def rows():
    rng = random.Random(7)
    out = []
    for i in range(1, 241):
        region = rng.choice(["east", "west", "north"])
        status = rng.choice(["completed"] * 8 + ["refunded", "cancelled"])
        if region == "west":            # 故意：west 没有退款和取消，错误的 SQL 在这里看不出来
            status = "completed"
        out.append((i, f"2026-{rng.randint(1, 3):02d}-{rng.randint(1, 28):02d}", region,
                    rng.choice(["hardware", "software", "services"]),
                    round(rng.uniform(10, 500), 2), status, f"user{rng.randint(1, 30)}@example.com"))
    return out


def _base(schema="main"):
    db = sqlite3.connect(":memory:")
    db.execute(f"CREATE TABLE {schema}.orders(id INTEGER, order_date TEXT, region TEXT, category TEXT,"
               " amount REAL, status TEXT, customer_email TEXT)")
    db.executemany(f"INSERT INTO {schema}.orders VALUES (?,?,?,?,?,?,?)", rows())
    return db


def _policy_select(role, source):
    regions, clear = ROLES.get(role, ((), False))
    email = "customer_email" if clear else "'***@' || substr(customer_email, instr(customer_email, '@') + 1)"
    where = f"region IN ({','.join(repr(r) for r in regions)})" if regions else "0"
    return f"SELECT {COLUMNS.replace('customer_email', email + ' AS customer_email')} FROM {source} WHERE {where}"


def view_session(role):
    """写法 A：temp view 加 authorizer，只放行“由名为 orders 的 view 发起”的对底表的读。有漏洞，见 Lab。"""
    db = _base()
    db.execute("CREATE TEMP VIEW orders AS " + _policy_select(role, "main.orders"))

    def authorize(action, table, column, schema, source):
        if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_FUNCTION):
            return sqlite3.SQLITE_OK
        if action == sqlite3.SQLITE_READ and (schema == "temp" or source == "orders"):
            return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY

    db.set_authorizer(authorize)
    return db


def snapshot_session(role):
    """写法 B：为这个会话复制一份过滤、脱敏后的表。agent 拿到的连接里根本没有别人的行。"""
    db = _base()
    db.execute("CREATE TABLE allowed AS " + _policy_select(role, "orders"))
    db.execute("DROP TABLE orders")
    db.execute("ALTER TABLE allowed RENAME TO orders")
    db.commit()
    db.execute("PRAGMA query_only = ON")

    def read_only(action, *_):
        ok = action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION)
        return sqlite3.SQLITE_OK if ok else sqlite3.SQLITE_DENY

    db.set_authorizer(read_only)
    return db
