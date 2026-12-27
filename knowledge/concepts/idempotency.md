---
slug: idempotency
title: Idempotency
zh: 幂等性
kind: lesson
short: 同一个操作执行一次和执行多次效果相同，使超时后的重试变得安全
importance: core
difficulty: 3
depth: L4
depth_why: 能独立实现带 idempotency key 的接口，处理并发重复、参数不一致和中途崩溃
prerequisites: [retries-backoff, transaction-acid]
related: [message-queues, durable-execution, api-design]
capabilities: [CAP-05]
refs: [RES-GEN-06, RES-GEN-09]
sources:
  - https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/
  - https://docs.stripe.com/api/idempotent_requests
  - https://docs.temporal.io/activity-definition
checked: 2026-12-27
---

## 是什么

一个操作如果执行一次和执行多次，系统最后的状态一样，就叫**幂等**的（idempotent）。“把订单状态设为已取消”是幂等的；“余额减 80”不是。

## 为什么需要

手机端提交一笔 80 元付款，网络在返回途中断了。客户端按[超时与重试](retries-backoff.md)的规则再发一次。服务端看到的是两个一模一样的请求。它要做的是：扣一次，两次都回答“成功”。

重复的来源比想象多：客户端重试、用户连点两下、网关重发、[消息队列](message-queues.md)重新投递、任务崩溃后重跑。

## 最简单的办法

先查后做：

```python no-run
if not db.exists("SELECT 1 FROM payments WHERE order_id=?", order_id):
    charge(order_id, amount)
    db.insert(order_id)
```

## 它哪里不够

**并发。** 两个重复请求几乎同时到达，都查到“不存在”，都去扣款。这是典型的 check-then-act 竞态，见[互斥锁与竞态](synchronization.md)。

**中途崩溃。** `charge` 成功、`insert` 之前进程挂了。重试时查不到记录，又扣一次。反过来先记录再扣款，崩溃后则是记录说扣了、实际没扣。

**拿什么认重复。** 用“订单号”还行，但很多操作没有天然的唯一键。用“内容相同”判断也不对：用户确实可能想买两次同样的东西。区分“重试”和“又一次”的只有客户端的意图。

## 怎么工作

### 第一步：客户端给每个意图一个 ID

客户端在**第一次尝试之前**生成一个随机的 idempotency key（幂等键），重试时原样带上。用户重新发起一笔新付款时换新的 key。如果每次重试都生成新 key，整个机制就失效了。

### 第二步：让数据库来裁决谁先到

给 key 建唯一约束。两个并发请求都去插入，只有一个成功。

### 第三步：记录 key 和做业务放进同一个事务

[事务](transaction-acid.md)保证两者一起成功或一起消失，于是“中途崩溃”只剩两种干净结果。AWS 的[文章](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)把这一点作为要求：记录幂等 token 和相关变更必须是一个原子操作。

### 第四步：存下回应，重放回应

重复请求应该拿到和第一次等价的结果，而不是“已存在”错误，否则客户端无法分辨自己到底成功没有。

### 第五步：同一个 key 参数却不同，要报错

这几乎一定是客户端的 bug。存下请求参数的指纹，对不上就拒绝。

### 完整实现

```python
import sqlite3, json, hashlib

db = sqlite3.connect(":memory:", isolation_level=None)
db.executescript("""
CREATE TABLE account(id TEXT PRIMARY KEY, balance INT);
CREATE TABLE idem(key TEXT PRIMARY KEY, fingerprint TEXT, response TEXT);
INSERT INTO account VALUES('alice', 500);
""")

def pay(key, user, amount, crash=False):
    fp = hashlib.sha256(json.dumps([user, amount]).encode()).hexdigest()
    db.execute("BEGIN IMMEDIATE")              # 写事务，同一时刻只有一个
    try:
        row = db.execute("SELECT fingerprint, response FROM idem WHERE key=?", (key,)).fetchone()
        if row:
            db.execute("COMMIT")
            return json.loads(row[1]) if row[0] == fp else {"error": "key 被用于不同参数"}
        db.execute("UPDATE account SET balance=balance-? WHERE id=?", (amount, user))
        left = db.execute("SELECT balance FROM account WHERE id=?", (user,)).fetchone()[0]
        resp = {"ok": True, "balance": left}
        db.execute("INSERT INTO idem VALUES(?,?,?)", (key, fp, json.dumps(resp)))
        if crash:
            raise RuntimeError("进程在提交前崩溃")
        db.execute("COMMIT")
        return resp
    except Exception:
        db.execute("ROLLBACK")
        raise

try:
    pay("k1", "alice", 80, crash=True)
except RuntimeError as e:
    print(e)
print("第一次重试", pay("k1", "alice", 80))
print("第二次重试", pay("k1", "alice", 80))
print("换了金额", pay("k1", "alice", 90))
print("新的一笔", pay("k2", "alice", 80))
```

实测输出：

```text
进程在提交前崩溃
第一次重试 {'ok': True, 'balance': 420}
第二次重试 {'ok': True, 'balance': 420}
换了金额 {'error': 'key 被用于不同参数'}
新的一笔 {'ok': True, 'balance': 340}
```

和真实系统的差别：SQLite 整库只允许一个写者，所以“先查再插”在 `BEGIN IMMEDIATE` 里是安全的。多写者数据库（PostgreSQL、MySQL）应该**先插入 key**，靠唯一约束冲突发现重复，同时决定第二个请求是等待还是返回“处理中”。另外两处简化：真实接口的唯一约束要带上调用方（如 `(账户, key)`），避免不同用户的 key 相撞；示例没有检查余额是否够扣。

### 第六步：业务在外部系统时

扣款如果是调用第三方支付接口，就没法和本地事务原子化了。办法是分阶段：

```mermaid
flowchart TB
  A["事务1: 记 key，状态 pending"] --> B["调外部接口，带同一个 key"]
  B --> C["事务2: 存结果，状态 done"]
  B -->|超时或崩溃| D["恢复任务: 用同一 key 再调或查询"]
  D --> C
```

关键是把 key **传给下游**，让下游也能去重。下游不支持幂等且无法查询时，就做不到“恰好一次”，只能选择可能漏或可能重，并靠对账补救。

## 取舍

| 决定 | 得到 | 付出 |
|---|---|---|
| key 长期保存 | 很晚的重试也能认出 | 表不断增长 |
| key 定期过期 | 存储可控 | 过期后的重试会当成新请求 |
| 错误结果也缓存 | 行为确定 | 客户端要换 key 才能真正重试 |
| 重复请求返回首次回应 | 客户端逻辑简单 | 回应可能已过时（资源后来被删了） |

能用天然幂等的写法就不必建表：`SET status='cancelled'`、按主键 upsert（有则更新、无则插入）、带条件的更新 `... WHERE version = 3`。

## 工业应用

- **Stripe**：[POST 请求带 `Idempotency-Key` 头](https://docs.stripe.com/api/idempotent_requests)。文档说明 v1 API 会保存第一次执行的状态码和响应体（包括 500 错误），重试返回同样结果；参数不一致会报错；key 在至少 24 小时后可能被清除。
- **AWS EC2**：调用方提供 `ClientToken` 识别重复请求；同一 token 参数不同则返回校验错误。见 [Builders' Library](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)。
- **Temporal**：[建议 Activity 幂等](https://docs.temporal.io/activity-definition)，并用 Workflow Run ID 加 Activity ID 作为传给外部服务的 key。
- **Agent 工具调用**：模型或运行时重跑一步时，发邮件、下单类工具需要同样的 key，见[状态持久化与可靠执行](durable-execution.md)。

## 理解检查

1. `DELETE /cart/items/42` 第二次返回“不存在”，它还幂等吗？
   答：幂等看的是服务端状态，状态没变所以是。但客户端要能把这个回应当成“目标已达成”。
2. 为什么 key 必须由客户端生成，而不是服务端收到请求后生成？
   答：服务端分不清两个相同请求是重试还是两次操作；而且回应丢了，客户端根本拿不到服务端生成的值。
3. 如果把“记录 key”和“扣款”放进两个事务，会出现什么？
   答：两者之间崩溃时，要么记了没扣（重试被当成完成），要么扣了没记（重试再扣）。
4. 换场景：消费者从队列收到“给用户发 100 积分”，可能重复投递。怎么做？
   答：用消息里的业务 ID 建唯一约束，和加积分放在同一事务；插入冲突就直接确认消息。
5. key 保存 24 小时，但队列里的消息可能积压 3 天后重放，有什么问题？
   答：过期后重放会被当成新请求。保存期要长于最长可能的重试或重放窗口，或改用永久的业务唯一键。

## 练习

把上面的实现改成两阶段版本：外部支付用一个会随机超时的假函数（它自己按 key 去重），本地表带 `pending`/`done` 状态，并写一个恢复函数处理悬挂记录。完成标准：在任意一步注入崩溃后运行恢复，余额总是只扣一次，且没有记录停留在 `pending`。

## 深入：exactly-once

网络上做不到“消息恰好送达一次”。工程上说的 exactly-once 是**至少一次投递 + 幂等处理 = 效果恰好一次**。遇到产品宣称 exactly-once，要问它的边界在哪里：出了那个系统、写到外部时通常仍要自己幂等。
