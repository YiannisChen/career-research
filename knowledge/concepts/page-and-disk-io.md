---
slug: page-and-disk-io
title: Page and Disk I/O
zh: 页与磁盘读写
kind: lesson
short: 数据库按固定大小的页读写磁盘，查询快不快主要看要读几页
importance: core
difficulty: 1
depth: L2
depth_why: 能用“读了几页、写了几页”解释一个查询或写入为什么快或慢
prerequisites: []
related: [buffer-pool, table-storage]
capabilities: [CAP-11]
refs: [RES-GEN-12]
sources:
  - https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html
checked: 2026-12-27
---

## 是什么

**页（page）**是数据库读写磁盘的最小单位。InnoDB 默认一页是 [16KB](https://dev.mysql.com/doc/refman/8.4/en/innodb-physical-structure.html)，一页里装着许多行。哪怕你只要一行里的一个字段，数据库也要把它所在的整页读进内存。

## 为什么需要

假设订单表每行约 100 字节，一页大约装 160 行。表有 1,000 万行，就占 6 万多页，接近 1GB。

```sql
SELECT amount FROM orders WHERE id = 8765432;
```

你只要 8 个字节的结果。问题是：数据库要读几页才能拿到它？

## 最简单的办法

把行一条接一条写进文件，查的时候从头读到尾，这叫**全表扫描**。代码最简单，插入也快：直接追加在末尾。

## 它哪里不够

找一行平均要读一半的页，也就是 3 万多页。磁盘读取比内存访问慢几个数量级，固态硬盘也一样。同样的数据量，机械硬盘更糟，因为每次跳到新位置还要等磁头移动。

可以记一个直观的类比（只是类比）：内存像手边的笔记本，磁盘像图书馆书库。进书库一次很费时间，所以每次进去会抱一整摞书回来，并且尽量少进几次。

## 怎么工作

数据库把文件切成编号的页。要读第 500 页，直接算偏移量 `500 × 16KB` 读那一段。

```mermaid
flowchart TB
  F["数据文件"] --> P0["页 0<br/>行 1–160"]
  F --> P1["页 1<br/>行 161–320"]
  F --> P2["页 2<br/>行 321–480"]
```

于是优化的目标很清楚：**少读页**。

- 一次读进来的页，里面相邻的行是“免费”拿到的。所以经常一起查的数据放在一起很划算。
- 想不扫全表就知道某一行在哪一页，需要另一个结构来指路，这就是索引。
- 写入也按页：改一行会把整页标记为改过，之后整页写回。

## 取舍

| 页越大 | 页越小 |
|---|---|
| 顺序扫描时读取次数少 | 只要少量数据时浪费少 |
| 索引节点分叉多，树矮 | 缓存里能更精细地保留热数据 |
| 改一行要写回更多字节 | 分叉少，树更高 |

## 工业应用

- **InnoDB**：默认 16KB 页，实例初始化时可以改。
- **PostgreSQL**：[页大小通常为 8KB](https://www.postgresql.org/docs/current/storage-page-layout.html)。
- 云数据库把存储放到网络另一端后，“少读写”变成“少走网络”，思路相同。

## 理解检查

1. 表有 1,000 万行、每页 160 行，没有索引时按非唯一字段查询要读多少页？
   答：62,500 页，也就是全部。不扫完无法知道后面还有没有匹配行。
2. 为什么“只查一列”通常不比“查整行”省读取量？（默认按行存储时）
   答：读取单位是页，整行都在页里。只有覆盖索引或列式存储能改变这一点。
3. 两种表行数相同，一种每行 100 字节，一种 2KB。全表扫描哪个慢，慢多少？
   答：后者每页只装约 8 行，页数多约 20 倍，扫描大致也慢这么多。

## 练习

用 Python 自带的 SQLite 看页数。运行前先估一下两张表各占几页。

```python
import sqlite3
db = sqlite3.connect(":memory:")
for name, width in (("narrow", 40), ("wide", 800)):
    db.execute(f"CREATE TABLE {name}(id INTEGER PRIMARY KEY, note TEXT)")
    before = db.execute("PRAGMA page_count").fetchone()[0]
    db.executemany(f"INSERT INTO {name}(note) VALUES(?)", [("x" * width,)] * 10_000)
    print(name, "用了", db.execute("PRAGMA page_count").fetchone()[0] - before, "页")
print("页大小", db.execute("PRAGMA page_size").fetchone()[0])
```
