---
slug: replication
title: Replication
zh: 复制与读副本
kind: lesson
short: 把主库的日志发到别的机器重放；主库等不等对方确认，决定了会丢多少和慢多少
importance: core
difficulty: 2
depth: L2
depth_why: 能说清同步、半同步、异步各在什么时刻回复客户端，并处理读副本延迟造成的读不到自己刚写的数据
prerequisites: [redo-log]
related: [failover, quorum, consistency-models]
capabilities: [CAP-11, CAP-12]
refs: []
sources:
  - https://www.postgresql.org/docs/current/warm-standby.html
  - https://www.postgresql.org/docs/current/runtime-config-wal.html
  - https://github.com/mysql/mysql-server/blob/trunk/plugin/semisync/semisync_source_plugin.cc
  - https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html
checked: 2026-12-27
---

## 是什么

让几台机器各持有一份同样的数据。最常见的形式是**主从复制**：一台 primary（主库）接收写入，把改动日志发给若干 replica（副本），副本按顺序重放。

## 为什么需要

订单库只有一台机器。两个问题：磁盘坏了，数据没了；晚高峰 90% 是查询，一台机器的 CPU 打满。

[WAL](write-ahead-log.md) 只能扛进程崩溃和断电，扛不住这台机器本身坏掉。

## 最简单的办法

每天夜里备份到别处。读压力靠换更大的机器。

## 它哪里不够

下午 3 点磁盘坏了，丢掉从昨夜到现在的全部订单。从备份恢复可能要几小时，这期间服务不可用。机器也不能无限变大。

需要一份**持续追赶、随时可用**的副本。

## 怎么工作

主库本来就在写日志，把同一份日志流发给副本即可：

```mermaid
sequenceDiagram
  participant C as 客户端
  participant P as 主库
  participant R as 副本
  C->>P: COMMIT
  P->>P: 日志落盘
  P->>R: 发送日志
  R->>R: 落盘，稍后重放
  R-->>P: 确认
  P-->>C: 成功
```

关键问题只有一个：**主库在图里哪一步回复客户端？**

| 方式 | 何时回复 | 主库突然没了 | 副本慢或断开时 |
|---|---|---|---|
| 异步 | 本地落盘就回复 | 还没传出去的已提交事务丢失 | 主库不受影响 |
| 半同步 | 至少一个副本确认收到 | 那个副本上有 | 等待，部分实现超时后退回异步 |
| 同步 | 指定副本确认落盘或重放 | 该副本上有 | 写入阻塞 |

PostgreSQL 的流复制[默认异步](https://www.postgresql.org/docs/current/warm-standby.html)；同步时可以用 [`synchronous_commit`](https://www.postgresql.org/docs/current/runtime-config-wal.html) 选等到哪一步（`remote_write`、`on`、`remote_apply`）。MySQL 半同步插件默认 [`AFTER_SYNC`](https://github.com/mysql/mysql-server/blob/trunk/plugin/semisync/semisync_source_plugin.cc)：主库写完 binlog（binary log，MySQL 用来复制的日志）后先等副本回应，再在存储引擎里提交，因此别的会话不会先看到一个副本还没有的事务；它也有超时设置。

“收到日志”不等于“已重放”。副本确认收到后立刻查它，仍可能看不到新数据。

### 发什么内容

传日志有两类做法。**物理复制**传“哪个页改了什么”（PostgreSQL 流复制传 WAL），副本与主库几乎字节级一致，简单快速，但要求版本和结构匹配。**逻辑复制**传“哪张表哪一行变成什么”（MySQL 的 binlog 行格式是这一类），可以跨版本、只复制部分表、喂给搜索索引或数据仓库，代价是解析和应用更费事。订阅逻辑变更流去更新别的系统叫 CDC（Change Data Capture，变更数据捕获），它和 [Outbox](saga-outbox.md) 解决的是相邻问题。

另外要监控延迟本身：用“主库当前日志位置减去副本已重放位置”看积压量，比只看秒数可靠，因为主库空闲时基于时间的延迟读数会误导。

### 复制延迟

异步读副本落后几毫秒到几分钟不等。用户刚改了昵称，下一个请求读副本，看到旧昵称。常见处理：

1. 写后一小段时间内，该用户读主库。
2. 写入返回日志位置，读副本时要求它已重放到该位置。
3. 业务能接受旧数据的查询（报表、列表）才走副本。

这些是在补“读到自己的写”这类[一致性](consistency-models.md)保证。

### 复制扩读不扩写

每个副本都要重放全部写入。写是瓶颈时要[分片](sharding-partitioning.md)。

另一条路不是主从，而是写多数派副本，见 [Quorum](quorum.md) 和[共识](consensus-raft.md)。

### 新副本怎么加入

空机器不能只收“从现在开始”的日志。标准流程是两步：先取主库某一时刻的完整快照，并记下对应的日志位置；副本装好快照后，从那个位置起接着重放，直到追平。副本掉线重连也一样从自己的位置续传。

这带来一个运维坑：主库要为落后的副本保留日志。副本长时间离线，主库日志不断堆积，可能把磁盘写满；若直接删掉，这个副本就只能从快照重做。

### 多主和无主

让两台机器都接受写，可以就近写入、少一次切换，但同一行可能在两边被同时改，需要冲突处理规则（例如后写者胜，会静默丢掉另一次修改）。不想处理冲突，就要在写入时做多数派协调，付网络往返。[Aurora DSQL](aurora-dsql-architecture.md) 属于后一类。

## 取舍

| 得到 | 付出 |
|---|---|
| 读能力随副本数增加 | 副本数据可能旧 |
| 机器坏了有现成的接班人 | 同步则加延迟，异步则可能丢 |
| 跨地域放副本，读更近 | 跨地域同步的往返时间很贵 |

复制**不是备份**。误执行 `DELETE`，它会被忠实地复制到每个副本。备份和按时间点恢复仍然要有。

## 工业应用

Amazon RDS（见 [RDS 与 Aurora](rds-and-aurora.md)）把这几种方式做成了选项：

- [读副本是异步复制](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html)。
- Multi-AZ DB cluster 是[半同步](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html)：提交需要至少一个 reader 确认收到，不要求所有副本执行完。
- [Aurora](aurora-storage.md) 把持久化的复制下沉到存储层，计算副本读同一个存储卷。

## 理解检查

1. 异步复制下，客户端收到成功后主库硬盘损坏，这笔数据一定在吗？
   答：不一定。可能还没发到副本。
2. 只有一个同步副本，它宕机了会怎样？怎么改？
   答：主库的提交会一直等。可以配多个副本、要求其中任意几个确认，或接受超时降级并知道那时可能丢数据。
3. 用户上传头像后立即刷新看到旧图，数据库层面可能是什么原因？
   答：读走了有延迟的副本。让该用户刚写后读主库，或按日志位置等待。
4. 有 3 个读副本，写入量翻倍，再加 3 个副本能解决吗？
   答：不能。每个副本都要承受全部写入，主库还要多发日志。

## 练习

模拟两种复制在主库突然消失时的差别。先猜两个列表。

```python
def run_async():
    primary, replica, acked = [], [], []
    for i in range(1, 6):
        primary.append(i)
        if i <= 3:                          # 第 4 笔起网络变慢，日志没传到
            replica.append(i)
        acked.append(i)                     # 异步：不等副本就回复
    lost = [t for t in acked if t not in replica]
    print("async 已回复", acked, "切换后丢失", lost)

run_async()

def run_sync():
    replica, acked = [], []
    for i in range(1, 6):
        if i > 3:                           # 副本收不到，提交一直等
            break
        replica.append(i)
        acked.append(i)
    print("sync  已回复", acked, "切换后丢失", [t for t in acked if t not in replica])

run_sync()
```

异步回复了 1–5，丢失 4、5；同步只回复 1–3，没有丢失，但第 4 笔起不可写。给同步版加一个“超时后降级异步”，指出丢数据的窗口从哪一刻开始。
