---
slug: write-ahead-log
title: Write-Ahead Logging
zh: 预写日志（WAL）
kind: lesson
short: 改数据之前，先把“要改什么”顺序写进日志并落盘；崩溃后照着日志补回来
importance: core
difficulty: 2
depth: L3
depth_why: 能画出提交时哪些东西必须先落盘，能写出最小的日志加重放，并说清没落盘会丢什么
prerequisites: [buffer-pool, transaction-acid]
related: [redo-log, undo-log, fsync-durability, crash-recovery]
capabilities: [CAP-11, CAP-05]
refs: [RES-GEN-12]
sources:
  - https://www.postgresql.org/docs/current/wal-intro.html
  - https://www.postgresql.org/docs/current/runtime-config-wal.html
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-redo-log.html
  - https://github.com/mysql/mysql-server/blob/trunk/storage/innobase/handler/ha_innodb.cc
checked: 2026-12-27
---

## 是什么

**WAL**（Write-Ahead Logging，预写日志）是一条顺序规矩：**描述改动的日志记录必须先写到持久存储，对应的数据页才允许写回磁盘**。事务提交时，只需保证它的日志已经落盘，数据页可以以后慢慢写。

## 为什么需要

A 给 B 转 100 元。两行账户分别在第 7 页和第 90 页。按[缓冲池](buffer-pool.md)的做法，数据库先改内存里的两页，之后回复“提交成功”。

回复发出 1 秒后机器断电。内存没了，磁盘上两页还是旧的。用户看到成功，钱却没动。[事务](transaction-acid.md)承诺的持久性（Durability）就破了。

## 最简单的办法

提交前把改过的数据页全部写回磁盘，写完再回复。

## 它哪里不够

- **慢。** 为了改两行几十字节，要写两个整页（InnoDB 一页默认 16KB），两页在磁盘不同位置，是两次随机写。一个事务改 20 处就是 20 次。
- **不原子。** 第 7 页写完、第 90 页没写就断电，磁盘上钱扣了没加。更糟的是，单个页也可能只写了一半。

问题的根源是：提交时需要一个**又快、又能一次性说清楚整件事**的落盘动作。

## 怎么工作

换一种落盘对象。把改动写成小记录，追加到一个只在末尾增长的文件里：

```text
LSN 101  事务 T7  第 7 页：A 余额 500 → 400
LSN 102  事务 T7  第 90 页：B 余额 200 → 300
LSN 103  事务 T7  COMMIT
```

**LSN**（Log Sequence Number，日志序号）单调递增，表示记录在日志里的位置。提交流程变成：

```mermaid
sequenceDiagram
  participant T as 事务
  participant M as 内存页
  participant L as 日志文件
  participant D as 数据文件
  T->>M: 改第 7、90 页
  T->>L: 追加改动记录和 COMMIT
  L->>L: fsync 落盘
  L-->>T: 回复提交成功
  M->>D: 之后在后台写回脏页
```

为什么这样就够了？只要 COMMIT 记录在盘上，前面的改动记录也在（日志按顺序写）。崩溃后重启，照着日志把数据页补成应有的样子。COMMIT 记录不在盘上，就当这个事务没提交。于是“整件事是否发生”被压缩成**一条记录有没有落盘**。

为什么快？日志是顺序追加，一次落盘可以覆盖很多事务。PostgreSQL 文档指出，[只需刷 WAL 而不是每个改过的数据页，并且一次 fsync 可能提交许多并发小事务](https://www.postgresql.org/docs/current/wal-intro.html)。后者叫 **group commit**（组提交）。

### “写了”不等于“落盘了”

`write()` 返回时，数据往往还在操作系统的内存缓存里。要调用 `fsync` 才要求它写到设备上，细节见 [fsync 与持久化](fsync-durability.md)。所以每个数据库都有一个开关，决定提交时等到哪一步：

| 产品与设置 | 提交时做什么 | 可能丢什么 |
|---|---|---|
| InnoDB `innodb_flush_log_at_trx_commit=1`（默认） | 每次提交[写并刷盘](https://github.com/mysql/mysql-server/blob/trunk/storage/innobase/handler/ha_innodb.cc) | 存储如实刷盘时不丢已提交事务 |
| 同上 `=2` | 提交时写，每秒刷一次 | 操作系统崩溃或断电可能丢最近约 1 秒 |
| 同上 `=0` | 每秒写并刷一次 | mysqld 进程崩溃也可能丢 |
| PostgreSQL `synchronous_commit=off` | [不等本地刷盘](https://www.postgresql.org/docs/current/runtime-config-wal.html) | 最近一小段已回复的提交 |

注意第一行的前提：磁盘或虚拟化层如果谎报“已刷盘”，数据库无能为力。

### 日志里记什么

记“重做需要什么”的叫 redo，记“撤销需要什么”的叫 [undo](undo-log.md)。上面的示意记录两者都带。为什么两个方向都要：未提交事务的脏页也可能因内存紧张被提前写回，崩溃后要能撤掉（InnoDB 用 undo；PostgreSQL 保留旧行版本，让未提交的版本不可见，不做这种撤销）。重放与检查点见 [Redo Log 与检查点](redo-log.md)。

## 取舍

| 得到 | 付出 |
|---|---|
| 提交只需一次顺序追加加刷盘 | 同一改动写两次：日志一次，数据页以后一次 |
| 多个事务可以共享一次刷盘 | 日志盘的刷盘延迟直接决定提交延迟 |
| 崩溃后可恢复 | 恢复要时间，日志要回收 |
| 同一条日志还能用来复制和按时间点恢复 | 日志格式变成系统的重要接口 |

## 工业应用

- **PostgreSQL**：[WAL](https://www.postgresql.org/docs/current/wal-intro.html)。归档日志还能做 PITR（Point-In-Time Recovery，按时间点恢复）。
- **MySQL InnoDB**：叫 [redo log](https://dev.mysql.com/doc/refman/8.4/en/innodb-redo-log.html)，用于崩溃后修正数据文件。
- **复制**：把日志发给另一台机器重放，见[复制](replication.md)。[Aurora 存储](aurora-storage.md)把这个想法推到极端：网络上只传日志。
- **数据库之外**：[可靠执行](durable-execution.md)先记录“这一步要做什么、结果是什么”再继续，是同一个思路；[Outbox](saga-outbox.md) 则把待发消息和业务数据写进同一个数据库事务。这两处是类比，记录的内容并不相同。

## 理解检查

1. 提交成功后、脏页写回前断电，数据丢了吗？
   答：没有。改动记录和 COMMIT 已落盘，重启时重放到数据页。
2. 只写了改动记录、还没写 COMMIT 就崩溃，重启后应该看到什么？
   答：事务当作没提交。如果它的脏页已经写回，InnoDB 类系统要用 undo 信息撤销；PostgreSQL 只需让这些新版本不可见。
3. 为什么追加日志再写数据页，写两遍反而更快？
   答：用户等待的只是顺序追加的小写入和一次刷盘；分散的整页写可以在后台做，同一页改多次只写一次。
4. 一个 Agent 要调用支付接口，你在调用前先记日志“准备付款”。崩溃后看到这条记录，能直接重做吗？
   答：不能直接重做。外部调用可能已经成功。日志只说明“打算做过”，还需要[幂等键](idempotency.md)或向对方查询结果。这是和数据页重放的关键区别。

## 练习

下面是一个最小的键值库：先写日志，再改内存；“数据文件”故意从不写。运行前先猜：第二次打开时 A、B 各是多少？

```python
import json, os, tempfile

path = os.path.join(tempfile.mkdtemp(), "wal.log")

def commit(txn, changes, crash_before_commit=False):
    with open(path, "a") as f:
        for key, value in changes.items():
            f.write(json.dumps({"txn": txn, "key": key, "new": value}) + "\n")
        if not crash_before_commit:
            f.write(json.dumps({"txn": txn, "commit": True}) + "\n")
        f.flush()
        os.fsync(f.fileno())

def recover():
    with open(path) as f:
        records = []
        for line in f:
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                break                      # 写了一半的尾部记录，丢弃
    done = {r["txn"] for r in records if r.get("commit")}
    data = {}
    for r in records:
        if "key" in r and r["txn"] in done:
            data[r["key"]] = r["new"]
    return data

commit(1, {"A": 500, "B": 200})
commit(2, {"A": 400, "B": 300})
commit(3, {"A": 0, "B": 700}, crash_before_commit=True)
with open(path, "a") as f:
    f.write('{"txn": 4, "ke')              # 模拟断电时只写出半条
print(recover())
```

输出是 `{'A': 400, 'B': 300}`。然后自己改：每条记录加校验和，中间某条被改坏时应该停在哪里？完成标准：能说出为什么不能跳过坏记录继续读后面的。

这个模型只重做、不撤销，因为它从不把未提交的改动写进数据文件；真实数据库通常允许写，所以还需要撤销手段（undo，或 PostgreSQL 那样的多版本可见性）。
