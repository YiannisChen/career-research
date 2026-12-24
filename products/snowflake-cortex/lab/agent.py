"""写死规则的“agent”：plan -> generate SQL -> execute -> 返回结果或拒答。没有模型。"""
import pathlib
import re

import yaml

MODEL = yaml.safe_load((pathlib.Path(__file__).parent / "semantic.yaml").read_text(encoding="utf-8"))


def _find(section, text):
    return next((name for name, spec in MODEL[section].items() if any(w in text for w in spec["words"])), None)


def generate_sql(question, semantic=True):
    """semantic=False 模拟不看语义模型的生成器：凭列名猜指标，漏掉业务过滤条件。"""
    q = question.lower()
    metric, dim = _find("metrics", q), _find("dimensions", q)
    if metric is None:
        return None                      # 语义模型里没有的指标：拒答，不猜
    spec = MODEL["metrics"][metric]
    where = f" WHERE {spec['filter']}" if semantic else ""
    if dim is None:
        return f"SELECT {spec['expr']} FROM orders{where}"
    top = re.search(r"top (\d+)", q)
    tail = f" ORDER BY 2 DESC, 1 LIMIT {top[1]}" if top else ""
    return f"SELECT {MODEL['dimensions'][dim]['expr']}, {spec['expr']} FROM orders{where} GROUP BY 1{tail}"


def execute(db, sql, max_steps=200):
    """一次只执行一条语句；超过步数预算就中断（对应超时与成本上限）。"""
    ticks = [0]

    def budget():
        ticks[0] += 1
        return ticks[0] > max_steps

    db.set_progress_handler(budget, 1000)
    try:
        return db.execute(sql).fetchall()
    finally:
        db.set_progress_handler(None, 0)


def ask(db, question, semantic=True, trace=None):
    trace = trace if trace is not None else []
    sql = generate_sql(question, semantic)
    trace.append(("generate_sql", sql))
    if sql is None:
        return {"status": "refused", "rows": None, "sql": None}
    try:
        result = execute(db, sql)
    except Exception as e:               # 工具失败要变成结构化结果，不能让 loop 崩掉
        trace.append(("error", str(e)))
        return {"status": "error", "rows": None, "sql": sql}
    trace.append(("rows", len(result)))
    return {"status": "ok", "rows": result, "sql": sql}
