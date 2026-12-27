---
slug: lsm-tree
title: Log-Structured Merge Tree
zh: LSM Tree
kind: lesson
short: 写入先攒在内存里，批量写成不可修改的有序文件，后台再合并；用读和后台工作换写入速度
importance: useful
difficulty: 2
depth: L2
depth_why: 能画出写入和读取路径，并说出它和 B+ Tree 在读、写、空间上的取舍
prerequisites: [page-and-disk-io, b-plus-tree]
related: [buffer-pool, write-ahead-log, database-landscape]
capabilities: [CAP-11]
refs: []
sources:
  - https://www.cs.umb.edu/~poneil/lsmtree.pdf
  - https://github.com/google/leveldb
  - https://github.com/google/leveldb/blob/main/doc/impl.md
  - https://github.com/facebook/rocksdb/wiki/RocksDB-Overview
  - https://cassandra.apache.org/doc/latest/cassandra/architecture/storage-engine.html
checked: 2026-12-27
---

## 是什么

一种面向大量写入的存储结构。新数据先进内存，攒够一批后排序写成一个**不再修改**的文件，后台不断把这些文件合并（merge）。LSM 是 Log-Structured Merge 的缩写：像写日志一样只追加，之后再归并。

## 为什么需要

一个服务每秒写入 5 万条传感器读数，键是 `(设备, 时间)`，几万台设备交错到达。写得多，读得少，数据量远大于内存。

## 最简单的办法

放进 [B+ Tree](b-plus-tree.md)：每条写入找到它所属的叶页，原地改。

## 它哪里不够

设备很多时，相邻两次写入落在不同的叶页。[缓冲池](buffer-pool.md)装不下所有叶页，于是常常要先读入一页、改几十字节、再把整页（如 16KB）写回。假设一条记录 100 字节，而每次刷盘这页上只攒到一条改动，写盘量就是数据量的约 160 倍。

另一个极端是只把记录追加到文件末尾。写得最快，但查一个键要扫全部。

想要的是：写的时候像追加一样成批、顺序；读的时候仍然有序可查。

## 怎么工作

### 写入

```mermaid
flowchart TB
  W["写入"] --> L["追加到日志（防丢）"]
  W --> M["内存表 memtable（有序）"]
  M -->|满了| F["整体写成有序文件 SSTable"]
  F --> C["后台合并 compaction"]
```

1. 先追加到日志，崩溃后靠它重建内存内容（见[预写日志](write-ahead-log.md)）。
2. 插入内存里的有序结构 **memtable**。到这里就可以返回成功。
3. memtable 满了，整个按键顺序写成一个 **SSTable**（Sorted String Table，排好序的不可变文件）。一次顺序大写，代替许多次零散的页写入。

更新和删除也只是写一条新记录。删除写的是**墓碑（tombstone）**，表示“这个键没了”，用来盖住旧文件里的值。

### 读取

同一个键可能在 memtable 和多个文件里都有，**最新的为准**：先查 memtable，再从新到旧查文件。查一个根本不存在的键最惨，要查遍所有层。

缓解办法是每个文件配一个 **Bloom filter**：一小块内存结构，能回答“这个键一定不在”或“可能在”。它会误报但不会漏报，因此大多数无关文件不用读盘。范围查询帮不上这么多忙，要把多处结果归并起来。

### 合并

文件越攒越多，读越来越慢，旧版本和墓碑还占着空间。**compaction** 把几个有序文件做归并排序，只留每个键的最新值。

常见组织是分层（leveled）：刚写出的 L0 文件键范围可以重叠；从 L1 往下，每层内部文件互不重叠，容量逐层放大。查一个键时，L1 以下每层最多看一个文件。[LevelDB 的设计文档](https://github.com/google/leveldb/blob/main/doc/impl.md)里，每层上限大约是上一层的 10 倍。

### 动手看一看

```python
import random
random.seed(7)
DELETED = None
mem, tables, written = {}, [], 0          # tables：新的在前，每个是排好序的不可变字典

def put(k, v):
    global written
    mem[k] = v
    if len(mem) == 1000:                  # 内存表满了，整体排序写出
        tables.insert(0, dict(sorted(mem.items())))
        written += len(mem)
        mem.clear()

def get(k):
    for probes, t in enumerate([mem] + tables):
        if k in t:
            return t[k], probes + 1
    return DELETED, len(tables) + 1

def compact():
    global written
    merged = {}
    for t in reversed(tables):            # 从旧到新覆盖
        merged.update(t)
    live = {k: v for k, v in sorted(merged.items()) if v is not DELETED}
    written += len(live)
    tables[:] = [live]

for i in range(20_000):
    put(random.randrange(5000), i)
put(42, DELETED)                          # 删除 = 写一个墓碑

def report(label):
    total = sum(map(len, tables)) + len(mem)
    avg = sum(get(k)[1] for k in range(5000)) / 5000
    print(label, "文件", len(tables), "存储条目", total, "平均查几处", round(avg, 1), "写盘条目", written)

report("合并前:")
compact()
report("合并后:")
print("读已删除的 key 42:", get(42)[0])
```

输出：

```text
合并前: 文件 17 存储条目 17956 平均查几处 4.9 写盘条目 17000
合并后: 文件 1 存储条目 5861 平均查几处 1.8 写盘条目 21905
读已删除的 key 42: None
```

只有 5,000 个不同的键，合并前却存了近 1.8 万条：这是空间放大。合并让读和空间都变好，代价是又写了 4,905 条：这是写放大。这个模型省略了日志、Bloom filter、分层，并把全部数据一次合并；真实系统分批进行。

## 取舍

衡量存储结构常看三个“放大”：写放大（实际写盘量 / 用户写入量）、读放大（一次读要查几处）、空间放大（占用 / 有效数据）。三者很难同时小。

| | B+ Tree | LSM Tree |
|---|---|---|
| 写入 | 原地改页，零散时代价高 | 批量顺序写，吞吐高 |
| 点查 | 路径稳定，几页 | 可能查多处，靠 Bloom filter |
| 范围查 | 顺着叶子走 | 归并多个有序来源 |
| 空间 | 页内有空隙 | 旧版本待合并，文件紧凑 |
| 麻烦 | 页分裂 | compaction 抢 I/O，写太快时要限速 |

合并策略就是在三个放大之间选位置。[RocksDB](https://github.com/facebook/rocksdb/wiki/RocksDB-Overview) 默认 level 风格偏向省空间，universal 风格用更高的读和空间放大换更低的写放大。

## 工业应用

- **原始论文**：O'Neil 等人的 [The Log-Structured Merge-Tree](https://www.cs.umb.edu/~poneil/lsmtree.pdf)。
- **LevelDB / RocksDB**：嵌入式键值库，适合读源码；[LevelDB](https://github.com/google/leveldb) 更小。
- **Apache Cassandra**：[commit log、memtable、SSTable、compaction](https://cassandra.apache.org/doc/latest/cassandra/architecture/storage-engine.html) 一一对应本页的四步。
- “内存攒批、不可变文件、后台合并”这个套路在搜索索引和时序数据系统里也很常见（我推断其动机相同；具体实现各查各的文档）。

## 理解检查

1. 为什么 LSM 写得快？它把哪种写换成了哪种？
   答：把分散的原地页写换成内存插入加批量顺序写文件（外加顺序追加日志）。
2. 删除一个键后磁盘占用为什么可能先变大？
   答：删除写入一条墓碑，旧值要等合并到它所在的层才真正丢掉。
3. 墓碑太早丢掉会怎样？
   答：更老的文件里还有旧值时，它会“复活”。
4. 换场景：一个系统 95% 是按主键读、很少写，选哪种？
   答：通常 B+ Tree 类（常见关系数据库）。读路径稳定，写放大的劣势不重要。仍应以实测为准。

## 练习

给上面代码里的每个文件加一个“可能包含”的过滤器（用一个位数组和两个哈希函数实现 Bloom filter），统计实际需要打开的文件数。完成标准：查已有键的结果完全不变，平均打开文件数明显下降，且能解释为什么偶尔仍会打开不含该键的文件。
