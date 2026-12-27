---
slug: redo-log
title: Redo Log and Checkpoint
zh: Redo Log 与检查点
kind: lesson
short: redo 记录让已提交的改动能重做；检查点说明哪个位置之前不用再重做，日志才能回收
importance: core
difficulty: 2
depth: L2
depth_why: 能解释检查点为什么存在、重放为什么可以重复执行、刷脏页太慢时写入为什么会卡
prerequisites: [write-ahead-log]
related: [buffer-pool, crash-recovery, replication]
capabilities: [CAP-11]
refs: []
sources:
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-redo-log.html
  - https://www.postgresql.org/docs/current/wal-configuration.html
  - https://www.postgresql.org/docs/current/runtime-config-wal.html
  - https://github.com/mysql/mysql-server/blob/trunk/storage/innobase/buf/buf0dblwr.cc
checked: 2026-12-27
---

## 是什么

**Redo log**（重做日志）记录“数据页要改成什么样”，崩溃后用它把没来得及写回数据文件的改动重做一遍。**检查点**（checkpoint）是日志上的一个标记：它之前的改动已经在数据文件里了，恢复从这里开始即可。

## 为什么需要

[WAL](write-ahead-log.md) 让提交变快，但留下两个问题。一个库每秒产生 10MB 日志（示例假设），一天约 860GB。日志不能无限长；重启时也不能从头重放三个月。

## 最简单的办法

保留全部日志，重启时从第一条开始重放到最后一条。

## 它哪里不够

磁盘会满，恢复时间随系统运行时长线性增加。要能回答一个问题：**哪些旧日志再也用不到了？**

只有当某条改动所在的脏页已经写回数据文件，这条日志对崩溃恢复才没用了。所以回收日志的前提是刷脏页。

## 怎么工作

### 检查点

最朴素的做法：暂停所有写入，把[缓冲池](buffer-pool.md)里的脏页全部写回，记下当前 LSN，然后放行。问题是暂停太久。

实际做法是**边写边刷**：后台持续写回脏页，检查点推进到“最老的那个还没写回的改动”之前。

```mermaid
flowchart TB
  A["LSN 100 之前：已在数据文件，可回收"] --> B["检查点 = 100"]
  B --> C["100 到 180：可能只在内存和日志里，恢复时重放"]
  C --> D["日志末尾 = 180"]
```

InnoDB 把检查点 LSN 记在 redo 文件头里，[恢复时从最新的检查点 LSN 开始](https://dev.mysql.com/doc/refman/8.4/en/innodb-redo-log.html)；redo 文件总大小由 `innodb_redo_log_capacity` 控制，空间紧张时脏页会被更积极地刷出。PostgreSQL 在检查点时[把脏页刷盘并写一条检查点记录](https://www.postgresql.org/docs/current/wal-configuration.html)，默认每 5 分钟或 WAL 快超过 1GB 时触发，并把刷盘 I/O 摊开在两次检查点之间。

### 重放必须可以重复

恢复到一半又崩溃，下次还得重放。所以重做同一条记录两次，结果必须一样。

办法：每个数据页记住“最后应用到哪个 LSN”（pageLSN）。重放时，记录的 LSN 不大于 pageLSN 就跳过。这样“加 100”这种不能重复执行的操作也安全。这和[幂等](idempotency.md)是同一类问题，用的是同一种手法：**记录已经做过什么**。

### 先写缓冲，再刷盘

日志记录也不是一产生就写磁盘。它先进内存里的日志缓冲，提交时、缓冲快满时或后台定时写出去。因为日志是一个顺序流，事务 T 要求“刷到 LSN 102”时，102 之前别的事务的记录也顺带落盘了；反过来，一次刷盘可以同时满足多个正在等待的提交，这就是 group commit 能省 fsync 次数的原因。并发越高，每次刷盘分摊到的事务越多。

它也带来一个直觉上容易错的地方：单线程一条条提交时，每个事务都要单独等一次刷盘，吞吐被刷盘延迟卡死。假设一次刷盘 2 毫秒，串行最多每秒约 500 次提交。把多行写入放进一个事务，或让多个连接并发提交，才能突破这个数。

### 半页写

页是 16KB 或 8KB，设备保证原子写入的单位可能更小。断电时一页可能一半新一半旧，日志里“在偏移 120 处改 8 字节”这种记录无法修好一个本身已损坏的页。两种常见对策：

- PostgreSQL 的 `full_page_writes`：[检查点后第一次改某页时，把整页写进 WAL](https://www.postgresql.org/docs/current/runtime-config-wal.html)。
- InnoDB 的 doublewrite buffer：页先写到一个专门区域再写到原位置，用来[防 torn write](https://github.com/mysql/mysql-server/blob/trunk/storage/innobase/buf/buf0dblwr.cc)。

这也解释了一个现象：PostgreSQL 检查点刚过时，WAL 量常常突增。

### 一次提交和它的数据页走过的时间线

用三个位置看清关系（数值是示例）：

| 时刻 | 事件 | 日志末尾 | 已刷盘 | 检查点 |
|---|---|---|---|---|
| 1 | T 改页 p1，记录 LSN 101 进日志缓冲 | 101 | 90 | 90 |
| 2 | T 提交，COMMIT 记录 102，刷盘到 102 | 102 | 102 | 90 |
| 3 | 别的事务继续写 | 150 | 140 | 90 |
| 4 | 后台把 p1 等旧脏页写回 | 150 | 150 | 125 |

时刻 2 之后 T 已经持久，虽然 p1 还是脏页。时刻 4 之后，125 之前的日志才可以回收。注意顺序约束：p1 写回磁盘之前，日志必须至少刷到 p1 的 pageLSN，这正是“日志先行”。

假如刷脏页跟不上写入，“日志末尾”和“检查点”的距离越拉越大，直到日志空间用完。那时新事务只能等检查点前进，监控上表现为提交延迟突然升高。排查时看这个距离和磁盘写入带宽。

## 取舍

| 检查点 | 频繁 | 稀疏 |
|---|---|---|
| 恢复时间 | 短 | 长 |
| 脏页写回 | 多，同一页被反复写 | 少，合并得多 |
| 日志空间 | 小 | 大 |

日志容量设得太小，写入高峰时数据库被迫急着刷脏页，应用看到的是提交延迟周期性抖动。

## 工业应用

- **InnoDB、PostgreSQL**：如上。
- **Aurora**：计算节点只把 redo 记录发给存储层，页由存储层在后台生成，见 [Aurora 存储](aurora-storage.md)。
- **别处**：消息消费者保存 offset、长任务保存进度快照，都是“检查点之前不用重做”的类比，见[可靠执行](durable-execution.md)。

## 理解检查

1. 检查点推进到 LSN 100，意味着什么？
   答：100 之前的改动都已在数据文件中，崩溃恢复不需要更早的日志（归档和复制可能仍需要保留）。
2. 为什么有了 pageLSN，重放两次也安全？
   答：第二次发现页的 LSN 已经不小于记录的 LSN，直接跳过。
3. 一个流处理任务每处理 1000 条消息保存一次进度。崩溃后会发生什么，怎么避免重复扣款？
   答：从上次进度重来，最多重复处理约 1000 条。处理动作要幂等，或把结果和进度放进同一个事务。

## 练习

运行前先猜两次恢复各自重放了几条。

```python
log = [(1, "p1", +100), (2, "p2", +50), (3, "p1", -30), (4, "p2", +5)]  # (LSN, 页, 增量)
disk = {"p1": (100, 1), "p2": (0, 0)}      # 页 -> (值, pageLSN)，p1 已含 LSN 1

def recover(disk, checkpoint=0):
    applied = 0
    for lsn, page, delta in log:
        value, page_lsn = disk[page]
        if lsn <= checkpoint or lsn <= page_lsn:
            continue
        disk[page] = (value + delta, lsn)
        applied += 1
    return applied

print("第一次重放", recover(disk), disk)
print("再来一次  ", recover(disk), disk)
```

第一次重放 3 条，得到 `p1=(70, 3)`、`p2=(55, 4)`；第二次重放 0 条，值不变。试着去掉 pageLSN 判断，看错成多少。
