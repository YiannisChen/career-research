---
slug: distributed-storage
title: Distributed Storage and Erasure Coding
zh: 分布式存储与纠删码
kind: lesson
short: 把文件切块放到多台机器上；用整份副本或纠删码换取丢盘后仍能读出数据
importance: background
difficulty: 3
depth: L2
depth_why: 能算出副本和纠删码的空间开销与可容忍故障数，说清修复代价和适用数据
prerequisites: [replication, quorum, consistent-hashing]
related: [cloud-storage, aurora-storage, distributed-computation]
capabilities: [CAP-12, CAP-10]
refs: []
sources:
  - https://static.googleusercontent.com/media/research.google.com/en//archive/gfs-sosp2003.pdf
  - https://docs.ceph.com/en/latest/rados/operations/erasure-code/
  - https://www.usenix.org/conference/atc12/technical-sessions/presentation/huang
checked: 2026-12-27
---

## 是什么

把大量文件切成块，分散存到很多台机器上，对外像一个整体。为了抗故障，要么存多份**副本**，要么用**纠删码（erasure coding）**：把数据分成 k 块，再算出 m 块校验，共 k+m 块中任意拿到足够的块就能还原（Reed-Solomon 这类码是任意 k 块）。

## 为什么需要

要存 1 PB 日志和备份。单机装不下；几千块盘里每天都可能有坏的。三副本要买 3 PB 磁盘。

## 最简单的办法

每个文件整个复制到三台机器上。

## 它哪里不够

超大文件单机放不下，读写吞吐受一台限制。三副本空间开销 3 倍，对很少读的冷数据很浪费。

## 怎么工作

### 切块和元数据

以 [GFS（Google File System）论文](https://static.googleusercontent.com/media/research.google.com/en//archive/gfs-sosp2003.pdf)为例：文件切成 64 MB 的块，每块默认三副本，分散在不同机架；一个 master 管文件名到块的映射，客户端问清位置后**直接**和存数据的机器传输，数据不经过 master。每台存储机用校验和发现静默损坏，副本不足时自动补。这是一篇 2003 年的设计，后来的系统在元数据可扩展性等方面做法不同。

```mermaid
flowchart TB
  C["客户端"] -->|查块位置| M["元数据服务"]
  C -->|读写数据| D1["存储节点 1"]
  C --> D2["存储节点 2"]
  C --> D3["存储节点 3"]
```

### 纠删码：最小的例子

两个数据块 `a`、`b`，加一个校验块 `p = a XOR b`。任意丢一个都能从另两个算回来。开销 1.5 倍，容忍 1 个丢失。下面的代码把数据块换成 3 个，同样只加 1 个校验块，所以开销是 4/3。

```python
def xor(*blocks):
    out = bytearray(len(blocks[0]))
    for block in blocks:
        for i, x in enumerate(block):
            out[i] ^= x
    return bytes(out)

data = [b"hell", b"o wo", b"rld!"]
parity = xor(*data)
for lost in range(3):
    others = [d for i, d in enumerate(data) if i != lost]
    assert xor(parity, *others) == data[lost]
print(b"".join(data).decode(), "任丢一块可恢复；开销", (3 + 1) / 3)
```

输出 `hello world! 任丢一块可恢复；开销 1.3333333333333333`。单个 XOR 校验只能容忍丢 1 块，而且要先**知道**丢的是哪块（靠校验和）。容忍多块需要 Reed-Solomon 等更一般的编码。

| 方案 | 空间开销 (k+m)/k | 可丢块数 | 修复 1 块要读 |
|---|---|---|---|
| 三副本 | 3.0 | 2 | 1 份 |
| RS 4+2 | 1.5 | 2 | 4 块 |
| RS 6+3 | 1.5 | 3 | 6 块 |

### 代价在修复和小写

坏了一块盘，纠删码要从多台机器读 k 块再计算，网络和 I/O 压力大；修复期间这部分数据的读也要现场解码。改几个字节要更新校验块。所以常见安排是：新写的热数据用副本，变冷后转成纠删码。

有的编码专门降低修复代价：微软的 [Local Reconstruction Codes](https://www.usenix.org/conference/atc12/technical-sessions/presentation/huang) 增加局部校验，让常见的单块修复读更少的块。

### 放置和前提

“可丢 m 块”只在这些块**独立故障**时有意义。k+m 块要分到不同的机器、机架或[可用区](regions-availability-zones.md)。还要持续发现损坏并修复，否则坏块慢慢累积超过 m。

副本也可以用 [Quorum](quorum.md) 写：N=3、W=2 时单台慢不阻塞写。集合相交本身不等于线性一致，条件见那一页。

## 取舍

| 得到 | 付出 |
|---|---|
| 容量和吞吐随节点扩展 | 元数据服务要扩展和高可用 |
| 副本：读写简单、修复快 | 空间贵 |
| 纠删码：省空间 | 修复和降级读贵，小写放大 |

存储冗余防硬件故障，不防误删和程序写坏数据，备份仍然要有。

## 工业应用

- Ceph 支持纠删码存储池，文档说明[开销公式、可容忍故障数和性能代价](https://docs.ceph.com/en/latest/rados/operations/erasure-code/)。
- 云对象存储对使用者隐藏了这些细节，见[对象、块与文件存储](cloud-storage.md)；不要从它的耐久性承诺反推内部编码。

## 理解检查

1. RS 6+3 放在 3 台机器上，每台 3 块，能容忍几台故障？
   答：1 台（丢 3 块）。丢 2 台就丢 6 块，超过 3。放置决定实际容错。
2. 为什么纠删码更适合冷数据？
   答：冷数据很少改、很少读，省下的空间多于偶尔解码的代价。
3. 有三副本，还需要备份吗？
   答：需要。误删会同步到所有副本。
4. 换场景：训练数据集很大、只写一次反复读，怎么选？
   答：可以用纠删码或对象存储省空间，读热的部分在计算节点本地缓存。

## 练习

扩展上面的代码：把一个字节串按 k=4 分块（不足补零并记录原长度），加 XOR 校验和每块的哈希。完成标准：任意损坏或删除一块都能检测并恢复原字节串；损坏两块时明确报错，而不是返回错误数据；空输入和长度不是 4 的倍数都通过。
