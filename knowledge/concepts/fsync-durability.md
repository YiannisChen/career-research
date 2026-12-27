---
slug: fsync-durability
title: fsync and Durability
zh: fsync 与持久化
kind: lesson
short: write 返回时数据多半还在内存；fsync 要求它到达持久存储，这一步决定断电后还在不在
importance: core
difficulty: 2
depth: L2
depth_why: 能说清数据经过的每层缓冲和每种故障丢什么，解释数据库的刷盘配置在换什么
prerequisites: [file-system]
related: [write-ahead-log, redo-log, crash-recovery, replication]
capabilities: [CAP-12, CAP-05]
refs: [RES-GEN-10]
sources:
  - https://man7.org/linux/man-pages/man2/fsync.2.html
  - https://github.com/python/cpython/blob/3.13/Doc/library/os.rst
  - https://github.com/postgres/postgres/blob/REL_17_STABLE/doc/src/sgml/config.sgml
  - https://github.com/postgres/postgres/blob/REL_17_STABLE/doc/src/sgml/wal.sgml
  - https://github.com/mysql/mysql-server/blob/trunk/storage/innobase/handler/ha_innodb.cc
  - https://github.com/redis/redis/blob/7.4/redis.conf
checked: 2026-12-27
---

## 是什么

**持久化**（durability）指：系统回答“成功”之后，即使进程崩溃或断电，数据也还在。`fsync(fd)` 是向操作系统要求“把这个文件的内容交到持久存储上，完成了再返回”。

## 为什么需要

用户付款，服务把订单写进文件，回复“下单成功”。两秒后机房断电。重启后订单不在了，钱却扣了。代码里 `write` 明明没有报错。

## 最简单的办法

`f.write(order)`，没抛异常就当保存好了。

## 它哪里不够

数据要经过好几层，每层都可能暂存：

```mermaid
flowchart TB
  A["程序里的缓冲（Python/libc）"] -->|flush| B["内核页缓存"]
  B -->|fsync| C["磁盘设备缓存"]
  C --> D["持久介质"]
```

| 数据停在哪 | 进程崩溃 | 操作系统崩溃或断电 |
|---|---|---|
| 程序缓冲（只 `write`） | **丢** | 丢 |
| 页缓存（`flush` 之后） | 还在 | **丢** |
| 持久介质（`fsync` 成功后） | 还在 | 还在 |

这里 Python 文件对象的 `write` 只到第一层。[页缓存](file-system.md)之后由内核自己安排写回，可能过几秒甚至更久。

## 怎么工作

### 两步缺一不可

[Python 文档的建议](https://github.com/python/cpython/blob/3.13/Doc/library/os.rst)：对带缓冲的文件对象先 `f.flush()`，再 `os.fsync(f.fileno())`。Linux 的 [`fsync` 会连同设备缓存一起刷下去，阻塞到设备报告完成](https://man7.org/linux/man-pages/man2/fsync.2.html)。前提是硬件如实报告。

### 目录也要 fsync

新建或改名文件，改的是目录。[对文件 `fsync` 不保证它的目录项也到了磁盘](https://man7.org/linux/man-pages/man2/fsync.2.html)，需要再对目录 `fsync`。于是“安全地替换一个文件”是四步（写临时文件、对它 `fsync`、改名、对目录 `fsync`）：

```python
import os, tempfile

def atomic_write(path, data: bytes):
    folder = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=folder)
    with os.fdopen(fd, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())        # 1. 新内容落盘
    os.replace(tmp, path)           # 2. 原子换名
    d = os.open(folder, os.O_RDONLY)
    try:
        os.fsync(d)                 # 3. 目录项落盘
    finally:
        os.close(d)

folder = tempfile.mkdtemp()
target = os.path.join(folder, "order.json")
atomic_write(target, b'{"paid": false}')
atomic_write(target, b'{"paid": true}')
print(open(target, "rb").read(), os.listdir(folder))
```

输出：`b'{"paid": true}' ['order.json']`（适用于 Linux）。断电后看到的是旧版或新版，不会是半截。脚本本身只能验证正常路径，断电行为要靠故障注入测试。

顺序很重要：如果先改名、内容还没落盘就断电，可能得到一个名字正确但内容为空或不全的文件。

### fsync 失败了怎么办

直觉是重试。但写回失败后，[有些系统上页缓存里数据的状态是未知的，可能已被丢掉，第二次 `fsync` 却报告成功](https://github.com/postgres/postgres/blob/REL_17_STABLE/doc/src/sgml/config.sgml)。所以 PostgreSQL 默认（`data_sync_retry = off`）在刷数据失败时直接 PANIC 崩溃，重启后从日志重放。`fsync` 的错误不能忽略，也不能简单重试。

### 代价与 group commit

`fsync` 要等设备，比写内存慢几个数量级。假设一次 5 ms，串行地每个事务刷一次，每秒最多 200 个。让同一时间到达的 100 个事务把记录追加到同一个日志，**一起刷一次**，上限就变成约 20,000 个每秒，单个事务仍只等几毫秒。这叫 group commit。配合“先顺序追加日志、数据页以后再写”，就是[预写日志](write-ahead-log.md)。

### 用一个模型看清“谁丢了”

把前三层画成三个变量，对两种故障分别清掉对应的层：

```python
class Disk:
    def __init__(self):
        self.buf, self.cache, self.disk = [], [], []
    def write(self, x): self.buf.append(x)
    def flush(self):    self.cache += self.buf; self.buf = []
    def fsync(self):    self.disk += self.cache; self.cache = []
    def process_crash(self): self.buf = []
    def power_loss(self):    self.buf, self.cache = [], []
    def survivors(self):     return self.disk + self.cache

for crash in ("process_crash", "power_loss"):
    d = Disk()
    d.write("订单1"); d.flush(); d.fsync()
    d.write("订单2"); d.flush()
    d.write("订单3")
    getattr(d, crash)()
    print(f"{crash:>13}: {d.survivors()}")
```

输出：

```text
process_crash: ['订单1', '订单2']
   power_loss: ['订单1']
```

如果三个订单都已经回复了“成功”，那么在断电场景里有两个承诺没兑现。模型省略了设备缓存和“内核可能提前写回”：真实系统里订单 2 **也许**能活下来，但你不能指望它。设计持久化时要按最坏情况推理：**只有 `fsync` 成功返回过的数据才算数**。

所以回复客户端的时机就是承诺的边界：先 `fsync`，再回复成功。顺序反过来，刷盘配置写得再保守也有一个丢数据的窗口。

### 排查“数据丢了”时按层问

出了事故，依次问：应用在回复成功前调用 `flush` 和 `fsync` 了吗？返回值检查了吗？新建或改名的文件，目录刷了吗？数据库的刷盘配置是哪一档？下面的虚拟磁盘、网络盘或控制器缓存，断电时是否还守承诺？最后一项从应用代码里看不出来，要查硬件或云盘的文档。只测 `kill -9` 是不够的：它只模拟了进程崩溃，页缓存毫发无损，因此测不出忘了 `fsync`。

## 取舍

| 策略 | 断电最多丢什么 | 速度 |
|---|---|---|
| 每次提交都 `fsync` | 已确认的不丢 | 最慢，可用批量缓解 |
| 每秒刷一次 | 大约最近一秒 | 快很多 |
| 交给操作系统 | 不确定 | 最快 |

单机落盘也挡不住磁盘损坏或整台机器没了，那要靠[复制](replication.md)。反过来，只复制到多台内存里，同机房同时断电仍会丢。

## 工业应用

- **PostgreSQL**：`synchronous_commit` 默认 `on`，提交要等 WAL 刷盘；设为 `off` 则[可能丢最近一小段已确认的事务，但不会造成数据不一致](https://github.com/postgres/postgres/blob/REL_17_STABLE/doc/src/sgml/config.sgml)，最长约三倍 `wal_writer_delay`。[文档另讨论了盘缓存等可靠性问题](https://github.com/postgres/postgres/blob/REL_17_STABLE/doc/src/sgml/wal.sgml)。
- **MySQL InnoDB**：`innodb_flush_log_at_trx_commit` [默认 1：每次提交写并刷盘；0：每秒写并刷一次；2：提交时写、每秒刷一次](https://github.com/mysql/mysql-server/blob/trunk/storage/innobase/handler/ha_innodb.cc)。按上面的分层，2 能扛进程崩溃，扛不住断电。
- **Redis**：开启 AOF（append-only file，追加日志）后，[`appendfsync` 有 `always`、`everysec`、`no` 三档，默认 `everysec`](https://github.com/redis/redis/blob/7.4/redis.conf)。
- **Agent 系统**：任务执行到一半要能恢复，检查点同样要真的落盘，见[可靠执行](durable-execution.md)。

## 理解检查

1. 只调用了 `f.flush()`，进程随后被 `kill -9`，数据还在吗？机器断电呢？
   答：进程被杀时数据仍在页缓存，会被写回；断电则可能丢。
2. 为什么顺序追加一个日志再 `fsync`，比直接改十个分散的数据页各自刷盘好？
   答：一次顺序写和一次刷盘即可提交，多个事务还能合并；数据页之后慢慢写。
3. 断电测试中新建的文件整个不见了，但代码对文件做过 `fsync`，漏了什么？
   答：对所在目录做 `fsync`。
4. 换场景：消费者处理完消息先回 ack（确认），结果只写进了缓冲。会怎样？
   答：崩溃后消息不会重投，结果也没了。应在结果持久化之后再 ack，并让处理[幂等](idempotency.md)以应对重投（见[消息队列](message-queues.md)）。

## 练习

写一个追加日志的键值存储：每条记录带长度和校验和（`zlib.crc32`），启动时重放并丢弃末尾不完整的记录。提供 `sync_every=N` 参数。完成标准：把日志文件从任意字节处截断都能启动且只保留完整记录；实测 N=1 和 N=100 的吞吐并解释差距。
