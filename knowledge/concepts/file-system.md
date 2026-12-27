---
slug: file-system
title: File System and Page Cache
zh: 文件系统与页缓存
kind: lesson
short: 文件系统把名字映射到磁盘上的数据；页缓存让读写先在内存里完成
importance: useful
difficulty: 2
depth: L2
depth_why: 能区分文件名、inode 和文件描述符，说清 write 返回时数据在哪
prerequisites: [virtual-memory, syscalls-context-switch]
related: [fsync-durability, page-and-disk-io, buffer-pool]
capabilities: [CAP-12]
refs: [RES-GEN-10]
sources:
  - https://github.com/torvalds/linux/blob/master/Documentation/admin-guide/mm/concepts.rst
  - https://github.com/python/cpython/blob/3.13/Doc/library/os.rst
  - https://github.com/postgres/postgres/blob/REL_17_STABLE/doc/src/sgml/config.sgml
checked: 2026-12-27
---

## 是什么

磁盘提供的只是一大排编号的块。**文件系统**在上面提供名字、目录、权限和可增长的文件。**页缓存**（page cache）是内核用内存存放最近读写过的文件内容。

## 为什么需要

日志轮转时把 `app.log` 改名为 `app.log.1`，服务却还在往改名后的文件里写；删掉一个 50 GB 的日志，磁盘空间没有释放。要解释这两件事，得知道“文件名”和“文件”不是一回事。

## 最简单的办法

每个文件占一段连续的块，用一张表记“名字 → 起始块、长度”。读写都直接访问磁盘。

## 它哪里不够

文件变长时后面的块被占了；删删写写后空间碎裂；同一个配置文件被读一千次就读一千次盘。

## 怎么工作

### 名字、inode、文件描述符

- **inode**：文件本体的档案，记大小、权限、时间、数据块在哪。不记名字。
- **目录**：一张“名字 → inode 编号”的表。
- **文件描述符**（file descriptor, fd）：进程打开文件后得到的小整数，背后指向内核记录的打开状态（当前读写位置等），最终指向 inode。

```mermaid
flowchart TB
  D["目录项 app.log"] --> I["inode：大小、权限、块位置"]
  H["目录项 backup.log"] --> I
  F["进程的 fd 3"] --> I
  I --> B["数据块"]
```

所以改名只改目录项，已打开的 fd 不受影响；删除只是去掉一个名字，要等名字数归零**且**没有进程打开着，空间才回收。动手看一下：

```python
import os, tempfile

os.chdir(tempfile.mkdtemp())
with open("app.log", "w") as f:
    f.write("第一行\n")
ino = os.stat("app.log").st_ino

writer = open("app.log", "a")
os.rename("app.log", "app.log.1")        # 轮转
writer.write("第二行\n")
writer.flush()
print("改名后 inode 不变:", os.stat("app.log.1").st_ino == ino)
print("新内容进了:", open("app.log.1").read().split())

reader = open("app.log.1")
os.remove("app.log.1")                   # 删掉唯一的名字
print("目录里还有:", os.listdir("."))
print("打开着的仍可读:", reader.read().split())
```

输出：

```text
改名后 inode 不变: True
新内容进了: ['第一行', '第二行']
目录里还有: []
打开着的仍可读: ['第一行', '第二行']
```

这就是那两个现象：日志轮转后要让服务重新打开文件；删掉仍被打开的日志不释放空间。

### 页缓存

读文件时，内核[把数据放进页缓存，下次直接从内存给](https://github.com/torvalds/linux/blob/master/Documentation/admin-guide/mm/concepts.rst)。写文件时也只是写进页缓存，把页标成**脏页**（dirty），稍后再写回设备。于是 `write` 返回**不等于**数据已经落盘，后果见 [fsync 与持久化](fsync-durability.md)。

用空闲内存做缓存是正常现象：`free` 里“已用”很高不一定是问题，干净的缓存页可以随时丢弃。

### 原子改名

同一文件系统内，`rename` 覆盖已有文件是原子的：别人要么看到旧内容，要么看到新内容。所以更新配置文件的惯用法是先写临时文件再 [`os.replace`](https://github.com/python/cpython/blob/3.13/Doc/library/os.rst) 过去（跨文件系统时会失败）。

### 打开一个路径要读什么

打开 `/var/log/app.log`：从根目录的 inode 开始，读它的目录内容找到 `var`，再读 `var` 的找到 `log`，最后找到 `app.log` 的 inode 号并做权限检查。路径查找结果会缓存在内存里，所以通常很快。但一个目录塞几百万个小文件时，列目录和备份会很慢，常见做法是按哈希分子目录，或把小记录打包进大文件。

同一个文件被两个进程各自 `open`，各有自己的读写位置；`fork` 出来的父子进程则共用同一个打开状态，一方读过后另一方从后面接着读。多个进程追加同一日志时应用追加模式打开（`"a"`，即 `O_APPEND`），让“移到末尾再写”由内核一次完成。

## 取舍

| 设计 | 得到 | 付出 |
|---|---|---|
| 页缓存与延迟写回 | 读写快，可合并写 | 崩溃时丢脏页 |
| 文件由分散的块组成 | 易增长、少碎片问题 | 需要索引结构；连续性可能变差 |
| 日志式文件系统（journaling，先记下要做的修改） | 崩溃后结构可快速修复 | 额外写入；默认不一定保护你的文件**内容** |

## 工业应用

- **PostgreSQL** 有自己的缓冲区，但也依赖操作系统缓存，[文档因此建议 `shared_buffers` 从内存的 25% 起步](https://github.com/postgres/postgres/blob/REL_17_STABLE/doc/src/sgml/config.sgml)而不是占满。为什么数据库要自管缓存，见[缓冲池](buffer-pool.md)。
- **顺序读写**通常远快于随机读写，系统会预读后续页。这影响了[页与磁盘读写](page-and-disk-io.md)和 [LSM Tree](lsm-tree.md) 的设计。
- **对象存储**没有这套语义（通常不能原地改写，也没有原子的目录改名），见[对象、块与文件存储](cloud-storage.md)。

## 理解检查

1. `df` 显示磁盘满了，`du` 把文件加起来却差很多，可能是什么？
   答：有被删除但仍被进程打开的文件。`lsof +L1` 可以找出来。
2. 同一个大文件第二次读快很多，为什么？
   答：内容还在页缓存里。做性能测试要区分冷热缓存（见[测量性能](benchmarking.md)）。
3. 换场景：多个进程读同一个配置文件，你直接 `open(path, "w")` 重写它，可能出什么问题？
   答：读者可能看到空文件或半截内容。应写临时文件再原子改名。

## 练习

实现 `safe_update(path, text)`，用临时文件加 `os.replace`。开一个线程不停读取并校验内容完整。完成标准：直接覆盖的版本能读到不完整内容，替换版本一次也没有。
