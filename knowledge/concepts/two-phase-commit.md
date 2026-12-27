---
slug: two-phase-commit
title: Two-Phase Commit
zh: 两阶段提交与分布式事务
kind: lesson
short: 跨多个节点的事务先让每个参与者承诺“能提交”，再统一下达结果；协调者失联时参与者只能等
importance: core
difficulty: 3
depth: L2
depth_why: 能画出两个阶段各自必须落盘什么，并说明协调者在哪个时刻崩溃会让参与者卡住
prerequisites: [transaction-acid, write-ahead-log, partial-failure]
related: [saga-outbox, consensus-raft, aurora-dsql-architecture]
capabilities: [CAP-12, CAP-05]
refs: []
sources:
  - https://www.postgresql.org/docs/current/sql-prepare-transaction.html
  - https://arxiv.org/abs/2607.13276
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transaction-apis.html
  - https://docs.cloud.google.com/spanner/docs/whitepapers/life-of-reads-and-writes
checked: 2026-12-27
---

## 是什么

**2PC**（Two-Phase Commit，两阶段提交）让一个横跨多个节点的事务**要么全部提交，要么全部放弃**。一个**协调者**（coordinator）先问所有**参与者**（participant）“能不能提交”，全部同意才下令提交。

## 为什么需要

账户按用户[分片](sharding-partitioning.md)。A 在片 1，B 在片 2，A 转 100 给 B。单机[事务](transaction-acid.md)管不到两台机器：片 1 扣了钱，片 2 可能因为约束失败、磁盘满或宕机而没加上。

## 最简单的办法

应用依次在两个库上各开事务，两边 SQL 都成功后，先提交片 1，再提交片 2。

## 它哪里不够

片 1 提交成功后、片 2 提交前，应用崩溃或片 2 挂了。片 1 的提交收不回来，钱少了 100。

毛病在于：任何一方一旦单独提交，就没法反悔。需要一个中间状态：**我保证能提交，但还没提交，等你通知。**

## 怎么工作

```mermaid
sequenceDiagram
  participant C as 协调者
  participant P1 as 片 1
  participant P2 as 片 2
  C->>P1: prepare
  C->>P2: prepare
  P1-->>C: yes，已落盘
  P2-->>C: yes，已落盘
  C->>C: 记录决定 commit 并落盘
  C->>P1: commit
  C->>P2: commit
```

- **阶段一（prepare）**：参与者检查约束、拿好锁，把改动和“我已准备好”写进自己的 [WAL](write-ahead-log.md)。回答 yes 之后，它**放弃了单方面中止的权利**，即使重启也必须记得。
- **阶段二（commit / abort）**：协调者先把决定写进日志，这一刻事务的结果就定了；然后通知各方，失败就不停重发。任何一方回答 no 或超时，决定为 abort。

### 走一遍转账

片 1 收到 prepare：检查 A 余额不少于 100，锁住 A 这一行，写日志“事务 T：A 从 500 改到 400，已 prepare”，刷盘，回 yes。片 2 同样锁住 B 并记录。协调者收到两个 yes，写下“T：commit”并刷盘，再发通知。片 1 应用改动、释放锁。

换一种情况：片 1 发现 A 只有 60 元，回 no。协调者记录 abort，通知片 2 释放 B 的锁。此时片 2 的改动从未对别人生效，没有什么需要“补偿”。这就是它和 Saga 的差别：2PC 在提交前不暴露结果，代价是这段时间一直占着锁。

### 阻塞问题

参与者回答了 yes，然后协调者崩溃。它该提交还是放弃？

- 自己提交：也许另一个参与者投了 no。
- 自己放弃：也许协调者已经决定 commit 并通知了别人。

它只能**等协调者回来**，期间锁一直持有，挡住其他事务。这是 2PC 的根本弱点，不是实现问题。超时能解决投票前的故障，解决不了投票后的。

缓解办法是让协调者和参与者自身高可用：每个角色都是一组用[共识](consensus-raft.md)复制的副本，单台机器死掉时有别人接手同一份日志。

另一个弱点是延迟：比单机提交多出协调者与参与者之间的网络往返，以及参与者和协调者各自的刷盘。任何一个参与者慢，整个事务慢。

### 重启时各自怎么办

2PC 的正确性全靠“落盘的顺序”。节点重启后只看自己的日志：

| 节点 | 日志里最后是什么 | 做法 |
|---|---|---|
| 参与者 | 没有 prepare 记录 | 当作中止 |
| 参与者 | prepare，没有结果 | 保持锁，向协调者询问 |
| 参与者 | commit 或 abort | 按记录完成 |
| 协调者 | 没有决定记录 | 可以安全中止 |
| 协调者 | 有决定，没确认通知完 | 继续重发 |

重发意味着参与者可能收到两次 `commit`，所以处理必须[幂等](idempotency.md)：已经提交过就直接回复确认。

## 取舍

| 办法 | 保证 | 代价 |
|---|---|---|
| 2PC | 原子提交 | 阻塞、延迟高、所有参与者都要支持 |
| [Saga](saga-outbox.md) | 每步本地提交，失败时执行补偿 | 中间状态可见，补偿要自己写 |
| 把相关数据放同一分片 | 只需单机事务 | 依赖分片键设计，不总能做到 |

2PC 保证原子性，**不负责隔离性**。别的事务能否看到“一边提交了一边还没”的瞬间，由并发控制决定。

调用第三方支付接口没法 prepare，只能用幂等键、状态机和补偿。

## 工业应用

- **PostgreSQL**：[`PREPARE TRANSACTION`](https://www.postgresql.org/docs/current/sql-prepare-transaction.html) 把事务状态落盘，之后可由任意会话 `COMMIT PREPARED`。文档警告长时间停在 prepared 状态会继续持锁并妨碍 VACUUM。
- **Spanner**：[跨多个 split 的读写事务使用两阶段提交](https://docs.cloud.google.com/spanner/docs/whitepapers/life-of-reads-and-writes)。
- **DynamoDB**：事务接口[对每个条目做两次底层写：prepare 和 commit](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transaction-apis.html)，因此容量消耗翻倍。
- **Aurora DSQL**：跨多个 adjudicator 时用一个 [2PC 变体](https://arxiv.org/abs/2607.13276)。各 adjudicator 只投票和暂时承诺，最终整个事务作为**一条记录**原子写入一个 Journal；投票超时就放弃，其他事务继续。论文说它因此不算传统的原子提交协议，也不需要容错协调者。见 [DSQL 架构](aurora-dsql-architecture.md)。

## 理解检查

1. 参与者在回答 yes 之前超时没收到消息，能自己放弃吗？
   答：能。它还没承诺，协调者收不到 yes 只会决定 abort。
2. 回答 yes 之后协调者失联，为什么不能放弃？
   答：协调者可能已决定提交，且别的参与者已执行。
3. 有了 2PC，就保证别人看不到中间状态吗？
   答：不保证。各参与者收到 commit 的时间不同，需要隔离机制（快照时间戳、锁）配合。
4. 一个下单流程要改订单库、扣库存服务、发邮件，适合 2PC 吗？
   答：不适合。邮件无法 prepare，跨服务长时间持锁也不可接受。用 Saga 加 outbox。

## 练习

让协调者在不同时刻崩溃，看参与者状态。先猜三行输出。

```python
def run(crash_at):
    votes = {"P1": "init", "P2": "init"}
    decision_log = None
    def state():
        return ", ".join(f"{k}={v}" for k, v in votes.items())
    if crash_at == "before_prepare":
        return "参与者超时自行放弃: " + ", ".join(f"{k}=aborted" for k in votes)
    for p in votes:
        votes[p] = "prepared"
    if crash_at == "after_votes":
        return "卡住，持锁等待: " + state()
    decision_log = "commit"
    if crash_at == "after_decision":
        votes["P1"] = "committed"                  # 只通知到一半
        for p in votes:                            # 协调者重启，按日志补发
            if decision_log == "commit":
                votes[p] = "committed"
        return "恢复后: " + state()

for point in ("before_prepare", "after_votes", "after_decision"):
    print(point, "->", run(point))
```

扩展：给第二种情况加“协调者重启时日志里没有决定就发 abort”，说明为什么这样安全（决定从未落盘，没有参与者可能收到过 commit）。
