---
slug: saga-outbox
title: Outbox and Saga
zh: Outbox 与 Saga
kind: lesson
short: Outbox 保证改库和发消息不会只成一半；Saga 用一串本地事务加补偿完成跨服务流程
importance: useful
difficulty: 3
depth: L3
depth_why: 能找出代码里的双写漏洞并用 outbox 修好，能为一个流程设计补偿
prerequisites: [message-queues, transaction-acid]
related: [two-phase-commit, idempotency, durable-execution]
capabilities: [CAP-05, CAP-06]
refs: []
sources:
  - https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html
  - https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/saga.html
  - https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html
checked: 2026-12-27
---

## 是什么

两个解决“一件事跨多个系统”的模式。**Transactional outbox**（事务发件箱）：让“改数据库”和“发消息”不会只做一半。**Saga**：把跨服务的长流程拆成一串本地事务，失败时用反向操作补救。

## 为什么需要

订票服务要做两件事：在自己的库里写订单，再发“订单已创建”消息给出票、支付、通知服务。数据库和[消息队列](message-queues.md)是两个系统，没有一个共同的提交。

## 最简单的办法

```python no-run
db.commit(order)
queue.publish("OrderCreated", order.id)
```

## 它哪里不够

提交成功、发送前进程崩溃：订单存在，下游永远不知道。调换顺序先发后提交：提交失败时下游为一个不存在的订单出了票。这就是 **dual write**（双写）问题。`try/except` 补不了，因为进程可能在任意一行消失。

## 怎么工作

### Outbox：只写一个地方

把“要发的消息”当作一行数据，和订单写进**同一个[事务](transaction-acid.md)**。另有一个 relay（转发器）不断读这张表、发到队列、成功后标记已发。

```mermaid
flowchart TB
  S["订单服务"] -->|一个事务| D["订单表 + outbox 表"]
  R["relay"] -->|读未发送| D
  R --> Q["消息队列"]
  Q --> C["下游，按消息 ID 去重"]
```

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE orders(id TEXT PRIMARY KEY, status TEXT);
CREATE TABLE outbox(seq INTEGER PRIMARY KEY AUTOINCREMENT, event TEXT, sent INT DEFAULT 0);
""")
inbox, seen = [], set()

def create_order(oid):
    with db:
        db.execute("INSERT INTO orders VALUES(?, 'created')", (oid,))
        db.execute("INSERT INTO outbox(event) VALUES(?)", (f"OrderCreated:{oid}",))

def relay(crash_after_publish=False):
    for seq, event in db.execute("SELECT seq, event FROM outbox WHERE sent=0 ORDER BY seq").fetchall():
        inbox.append((seq, event))            # 发到队列
        if crash_after_publish:
            return                            # 还没来得及标记就崩溃
        with db:
            db.execute("UPDATE outbox SET sent=1 WHERE seq=?", (seq,))

create_order("o1")
create_order("o2")
relay(crash_after_publish=True)
relay()                                       # 重启后继续
for seq, event in inbox:
    print(seq, event, "忽略重复" if seq in seen else "处理")
    seen.add(seq)
```

实测输出：

```text
1 OrderCreated:o1 处理
1 OrderCreated:o1 忽略重复
2 OrderCreated:o2 处理
```

relay 在“发出”和“标记”之间崩溃就会重发。所以 outbox 保证**至少发一次**，下游仍要[幂等](idempotency.md)。也可以不轮询，而是让工具读数据库的变更日志（CDC，Change Data Capture，变更数据捕获）。

简化处：真实系统里多个并发事务的自增序号与提交顺序可能不一致，且多个 relay 要避免重复抢同一行。

### Saga：跨多个服务的流程

订机票、订酒店、扣款分属三个服务和三个库。[两阶段提交](two-phase-commit.md)能原子提交，但要求各方都支持，并在协调期间持锁等待。跨团队服务和第三方 API 通常做不到。

Saga 的做法：每步是本服务的一个本地事务，立即提交；后面某步失败，就按相反顺序执行前面各步的**补偿事务**。

```mermaid
sequenceDiagram
  participant O as 协调者
  participant F as 机票
  participant H as 酒店
  participant P as 支付
  O->>F: 订机票
  O->>H: 订酒店
  O->>P: 扣款
  P-->>O: 失败
  O->>H: 取消酒店
  O->>F: 取消机票
```

设计时要注意：

- 补偿是**新的业务动作**，不是回滚。扣款的补偿是退款，账单上两笔都在；发出去的邮件撤不回，只能再发一封更正。
- 把不可补偿的步骤放到最后。
- 瞬时故障应该**重试向前**，只有业务性失败（没房了、卡被拒）才补偿。
- 补偿也会失败，所以它必须幂等、可重试，实在不行告警人工处理。
- 协调者自己会崩溃，进度要持久化。

两种组织方式：**orchestration**（编排，一个协调者发号施令，流程清晰，协调者是要保证可靠的中心）和 **choreography**（编舞，各服务订阅事件自行接力，步骤少时简单，多了难以看清全局）。

### 缺了隔离

Saga 中间状态对外可见：机票订上了、还没扣款时，别人看到这个座位没了；之后补偿又放出来。常见缓解是显式的中间状态（`PENDING`、预占），让读者知道它还不算数。

## 取舍

| 办法 | 得到 | 付出 |
|---|---|---|
| 同库一个事务 | 原子且隔离 | 要求数据在一起 |
| 两阶段提交 | 跨库原子 | 参与方要支持，故障时可能阻塞 |
| Outbox | 本地改动和事件不分家 | 多一张表和 relay，下游去重，有延迟 |
| Saga | 跨服务、不长时间持锁 | 无隔离，要设计并测试每个补偿 |

两者常一起用：Saga 的每一步用 outbox 发出下一步的事件。

## 工业应用

- AWS 的 [Transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) 指南给了订航班的例子，提醒处理重复消息和发送顺序。
- [Saga 模式指南](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/saga.html)区分 choreography 和 orchestration。
- 开源的 [Debezium outbox event router](https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html) 从变更日志读取 outbox 表并转发。
- 工作流引擎替你持久化协调者的进度，见[状态持久化与可靠执行](durable-execution.md)。Agent 执行多步带副作用的任务时，是同样的问题。

## 理解检查

1. 用了 outbox，下游还需要去重吗？
   答：需要。relay 可能在标记已发之前崩溃而重发。
2. 为什么不在数据库事务里直接调用消息队列？
   答：发出去的消息不会随事务回滚；事务还会在网络调用期间一直开着、持锁。
3. Saga 补偿和数据库回滚有何不同？
   答：回滚让改动从未可见；补偿是在已提交、已被别人看到的基础上再做一笔抵消。
4. 换场景：Agent 流程是“建工单、发通知邮件、调整账户额度”。顺序怎么排？
   答：可撤销的建工单和调额度在前（调额度可改回），不可撤销的邮件最后；每步记录状态和幂等键。若额度调整期间风险高，可先做预占、确认后生效。

## 练习

写一个三步订票的编排器，进度存 SQLite，任一步可注入“业务失败”或“崩溃”。完成标准：所有注入点重启后，系统最终要么三步都成功，要么已完成步骤全部补偿，且每个补偿执行效果只发生一次。
