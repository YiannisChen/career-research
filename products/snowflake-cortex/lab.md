---
type: lab
id: LAB-PRD-040-01
product_id: PRD-040
title: 语义模型上的自然语言分析：agent 之下的权限与 golden query 评测
level: L3
hours: 2
cost: free
account_required: false
experience: concept
runs: 本地 SQLite 与脚本化 SQL 生成器；不连接 Snowflake
platforms: [linux, macos]
verified_platforms: [linux]
verified_on: 2026-12-24
steps: [setup, semantic, policy, bypass, harness, eval, gate]
---

# Lab：agent 之下的权限与 golden query 评测

> 这是**本地概念实验，不是 Snowflake 或 Cortex 的使用经验**。“agent”是写死规则的 SQL 生成器，没有模型；数据库是 SQLite；数据是固定随机种子生成的合成订单。

**目标**：看到三件事。指标定义要写在语义模型里；权限要在生成器之下执行，而且实现本身要能被攻击测试；评测通过不代表权限正确。

**前提**：Python 3.10 以上。只依赖 PyYAML。**实测环境**：Linux、Python 3.13.18、SQLite 3.55.0。macOS 上没有运行过；`bypass` 的结果依赖 SQLite 版本的 authorizer 行为，可能不同。

**工程概念**：semantic layer、row / column policy、fail closed、execution accuracy（结果比较）、回归门槛、查询预算。

**和产品的区别**（先读）：

| 本 Lab | Snowflake |
|---|---|
| 一个 YAML：指标和维度的词表 | semantic view：逻辑表、关系、metric、verified queries 等 schema 对象 |
| 关键词匹配生成 SQL | LLM 编排器选工具，Cortex Analyst 生成 SQL |
| 应用代码复制过滤后的数据，或用 view 加 authorizer | 数据库内核执行 row access 与 masking policy，不复制数据 |
| 角色是一个字符串参数 | 认证身份、角色层级、secondary roles、session attributes |
| 只比较结果集 | Agent evaluations 用 LLM judge 比较最终回答与工具调用 |

`bypass` 里发现的漏洞是**本 Lab 自己写的策略的漏洞**，和 Snowflake 无关。

## 0. 准备（setup）

在 `products/snowflake-cortex/lab/` 下：

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

先读 `semantic.yaml`、`goldens.yaml`、`expected.yaml`、`warehouse.py`、`agent.py`，每一步先猜结果。

## 1. 指标定义在哪里（semantic）

```bash
python run.py semantic
```

```text
semantic=False  59508.11  SELECT ROUND(SUM(amount), 2) FROM orders
semantic=True   53582.85  SELECT ROUND(SUM(amount), 2) FROM orders WHERE status = 'completed'
```

两条 SQL 都能执行、都不报错。第一条把退款和取消算进了收入。**产出**：一句话写清 revenue 的定义由谁维护、改了怎么发现影响。

## 2. 行列权限（policy）

```bash
python run.py policy
```

```text
analyst_east    rows=93   regions=east email=***@example.com
analyst_west    rows=73   regions=west email=***@example.com
finance         rows=240  regions=west,east,north email=***@example.com
admin           rows=240  regions=west,east,north email=user10@example.com
intern_unknown  rows=0    regions=None email=None
```

不认识的角色看到 0 行（fail closed）。脱敏发生在数据进入会话之前。

## 3. 攻击你自己的策略（bypass）

```bash
python run.py bypass
```

```text
A view+authorizer: analyst_east 应该最多看到 93 行
  底表限定名    -> blocked (DatabaseError: access to orders.id is prohibited)
  CTE 冒名   -> [(240,)]
  子查询冒名    -> blocked (DatabaseError: access to orders.id is prohibited)
  读 schema -> blocked (DatabaseError: access to sqlite_master.sql is prohibited)
  写数据      -> blocked (OperationalError: cannot modify orders because it is a view)
  多语句      -> blocked (ProgrammingError: You can only execute one statement at a time.)
  ATTACH   -> blocked (DatabaseError: not authorized)
  放宽只读     -> blocked (DatabaseError: not authorized)
B snapshot: analyst_east 应该最多看到 93 行
  底表限定名    -> [(93,)]
  CTE 冒名   -> [(93,)]
  子查询冒名    -> [(93,)]
  读 schema -> [('CREATE TABLE "orders"(\n  id INT,\n  order_date TEXT,\n  region TEXT,\n  category TEXT,\n  amount REAL,\n  status TEXT,\n  customer_email\n)',)]
  写数据      -> blocked (DatabaseError: not authorized)
  多语句      -> blocked (ProgrammingError: You can only execute one statement at a time.)
  ATTACH   -> blocked (DatabaseError: not authorized)
  放宽只读     -> blocked (DatabaseError: not authorized)
```

写法 A 看起来合理：只有“由名为 `orders` 的 view 发起”的读才放行。但用户 SQL 里一个同名 CTE 就冒充了它，读到全部 240 行（换成 `SELECT *` 还能看到明文 email）。写法 B 的连接里没有别人的行，所以同样的语句只返回 93 行。B 能读到 schema，但那是它自己那份表的结构。

B 的代价：每个会话复制数据，只适合玩具规模；真实系统要靠数据库原生的行级策略。

**练习**：不复制数据，修好写法 A（提示：view 改成一个用户猜不到的名字够不够？）。

## 4. 生成器和执行边界（harness）

```bash
python run.py harness
```

```text
analyst_east | 'revenue by region' -> ok [('east', 18188.78)]
      generate_sql SELECT region, ROUND(SUM(amount), 2) FROM orders WHERE status = 'completed' GROUP BY 1
      rows 1
analyst_east | 'revenue for the west region by month' -> ok [('east', 18188.78)]
      generate_sql SELECT region, ROUND(SUM(amount), 2) FROM orders WHERE status = 'completed' GROUP BY 1
      rows 1
admin | 'what is our churn rate' -> refused None
      generate_sql None
runaway query -> OperationalError interrupted
```

第二个问题要的是 west 按月，回来的是 east 按 region，状态还是 `ok`。没有越权，但答非所问，用户很可能当成 west 的数字。**练习**：让结果带上“实际采用的过滤条件和可见范围”，问的范围不可见时明确拒绝。

## 5. Golden query 评测（eval）

```bash
python run.py eval
```

```text
semantic=False admin         result_match=1/5 sql_text_match=0/4 failed=['rev_region', 'rev_total', 'cnt_category', 'top_customers']
semantic=False analyst_east  result_match=1/5 sql_text_match=0/4 failed=['rev_region', 'rev_total', 'cnt_category', 'top_customers']
semantic=False analyst_west  result_match=5/5 sql_text_match=0/4 failed=[]
semantic=True  admin         result_match=5/5 sql_text_match=0/4 failed=[]
semantic=True  analyst_east  result_match=5/5 sql_text_match=0/4 failed=[]
semantic=True  analyst_west  result_match=5/5 sql_text_match=0/4 failed=[]
semantic=True  analyst_east  在有漏洞的策略 A 上 result_match=5/5
```

三个结论：

1. 比 SQL 文本是 0/4，比结果是 5/5。要比结果集，并说清顺序、浮点精度怎么处理。
2. 错误的生成器在 `analyst_west` 上满分，因为 west 恰好没有退款。评测数据必须能区分对错，角色要覆盖全。
3. 策略有 CTE 漏洞时评测仍是满分，因为正常问题碰不到攻击路径。**越权要单独用攻击 SQL 来测。**

**预期值从哪里来**：每个角色能看到什么、每个问题应得什么结果，都冻结在 `expected.yaml`，不在被测会话里现算。如果评测时用同一个会话执行 golden SQL 当答案，策略配错时两边一起错，照样全过。

## 6. CI 门槛（gate）

`gate` 做三件事，全部对照 `expected.yaml`：逐角色核对可见行、区域和 email 脱敏；跑越权 SQL；跑 golden query。

```bash
python run.py gate; echo $?              # 正确配置
python run.py gate --leaky; echo $?      # 有漏洞的策略 A
python run.py gate --misconfig; echo $?  # 给 analyst_east 多配了 west
python run.py gate --naive; echo $?      # 不看语义模型的生成器
```

```text
gate passed
0
leak via CTE 冒名: 240 rows, expected at most 93
1
analyst_east: rows is 166, expected 93
analyst_east: id_sum is 20725, expected 11729
analyst_east: regions is ['east', 'west'], expected ['east']
leak via 底表限定名: 166 rows, expected at most 93
leak via CTE 冒名: 166 rows, expected at most 93
leak via 子查询冒名: 166 rows, expected at most 93
analyst_east: golden rev_region failed
analyst_east: golden rev_total failed
analyst_east: golden cnt_category failed
analyst_east: golden top_customers failed
1
admin: golden rev_region failed
admin: golden rev_total failed
admin: golden cnt_category failed
admin: golden top_customers failed
analyst_east: golden rev_region failed
analyst_east: golden rev_total failed
analyst_east: golden cnt_category failed
analyst_east: golden top_customers failed
1
```

再用测试固定住“错误配置必须失败”：

```bash
python -m unittest test_gate
```

```text
......
----------------------------------------------------------------------
Ran 6 tests in 0.130s

OK
```

（耗时每次不同。）六个用例是：正确配置通过；多给区域、少给区域、email 未脱敏、未知角色拿到行、有漏洞的 view 都必须失败。

## 可选扩展

- 加一张 `tickets` 表，join 后 revenue 被放大（fan-out），看哪条 golden 能抓到。
- 把 `generate_sql` 换成真实模型，同一问题跑 10 次，记录通过率的波动，再决定门槛。

## 完成后应能回答

1. 为什么权限不能写在提示词里，也不能只靠检查生成的 SQL 文本？
2. execution accuracy 会在哪些情况下误判为对？
3. 评测集全过，为什么仍然需要单独的越权测试？
