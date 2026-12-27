---
slug: virtual-memory
title: Virtual Memory
zh: 虚拟内存与分页
kind: lesson
short: 每个进程看到自己的一套地址，由硬件按页翻译到物理内存，用到时才真正分配
importance: core
difficulty: 2
depth: L2
depth_why: 能解释地址翻译、缺页和 TLB，并用它们说明内存占用数字、OOM 和访问顺序对性能的影响
prerequisites: [processes-and-threads]
related: [stack-heap-gc, file-system, buffer-pool, containers-isolation]
capabilities: [CAP-12]
refs: [RES-GEN-10]
sources:
  - https://github.com/torvalds/linux/blob/master/Documentation/admin-guide/mm/concepts.rst
  - https://github.com/postgres/postgres/blob/REL_17_STABLE/doc/src/sgml/runtime.sgml
  - https://github.com/torvalds/linux/blob/master/Documentation/admin-guide/cgroup-v2.rst
  - https://man7.org/linux/man-pages/man2/fork.2.html
checked: 2026-12-27
---

## 是什么

程序里的地址不是内存条上的真实位置，而是**虚拟地址**。每次读写时，CPU 里的 MMU（memory management unit，内存管理单元）按操作系统维护的表，把它翻译成**物理地址**。翻译的单位是固定大小的**页**（常见 4 KB）。

## 为什么需要

一台 16 GB 内存的机器同时跑浏览器、数据库和几十个服务进程。三个问题：

1. 程序编译时并不知道自己会被放到内存哪里。
2. 一个进程的错误指针不能改到另一个进程。
3. 各程序申请的内存加起来常常超过 16 GB，但大部分从来没被用到，或很久没碰。

## 最简单的办法

让程序直接用物理地址，操作系统给每个进程分一段**连续**内存，记下起点和长度，越界就拦住。

## 它哪里不够

进程来来去去之后，空闲内存碎成很多小段。总共空着 2 GB，却找不出一段连续的 1 GB。进程想变大时后面已经有人，只能整段搬家。而且分给它就占着，用不用都一样。

## 怎么工作

### 切成页

把虚拟地址空间和物理内存都切成 4 KB 的块。任意虚拟页可以放到任意物理页框，连续的假象由**页表**维持：虚拟页号 → 物理页框号，外加权限位（可读、可写、可执行、是否在内存）。地址低 12 位是页内偏移，原样保留。

```mermaid
flowchart TB
  V["虚拟地址 = 页号 + 偏移"] --> T{"TLB 里有吗"}
  T -->|有| P["物理地址"]
  T -->|没有| W["查页表"]
  W -->|页在内存| P
  W -->|不在| F["缺页：内核分配或从磁盘读入"]
  F --> P
```

两个问题随之出现，各有解法：

**页表太大。** 48 位地址空间、4 KB 页，有 2³⁶ 个虚拟页，每项 8 字节就是 512 GB。解法是**多级页表**：做成树，没用到的大片地址连下层表都不建。

**翻译太慢。** 查多级页表本身要访问好几次内存。CPU 用 [TLB（translation lookaside buffer）缓存最近的翻译结果](https://github.com/torvalds/linux/blob/master/Documentation/admin-guide/mm/concepts.rst)。TLB 很小，所以**访问的局部性**直接影响性能。下面模拟一个 64 项、按 LRU（最近最少使用）淘汰的 TLB，读同样多次数，只是顺序不同：

```python
from collections import OrderedDict

def misses(addresses, entries=64, page=4096):
    tlb, n = OrderedDict(), 0
    for a in addresses:
        vpn = a // page
        if vpn in tlb:
            tlb.move_to_end(vpn)
        else:
            n += 1
            tlb[vpn] = True
            if len(tlb) > entries:
                tlb.popitem(last=False)
    return n

rows = cols = 512                       # 512x512，每个元素 8 字节
by_row = [(r * cols + c) * 8 for r in range(rows) for c in range(cols)]
by_col = [(r * cols + c) * 8 for c in range(cols) for r in range(rows)]
print("按行访问 miss:", misses(by_row))
print("按列访问 miss:", misses(by_col))
```

输出：

```text
按行访问 miss: 512
按列访问 miss: 262144
```

每行正好 4 KB。按行走，一页用 512 次；按列走，每次跳到另一页，512 页轮着来，64 项装不下，次次落空。这是简化模型：真实硬件有多级 TLB 和预取。

### 用到才给

`malloc` 成功时内核往往只记下“这段地址合法”。第一次写某页时硬件发现没有对应页框，触发**缺页**（page fault），内核这时才分配并清零。这叫 demand paging（按需分页）。同一机制还能做到：

- **读文件**：把文件映射进地址空间（`mmap`），访问到哪页读哪页。
- **fork 快**：父子先共享物理页并标成只读，谁写谁复制（[copy-on-write](https://man7.org/linux/man-pages/man2/fork.2.html)）。
- **内存不够时**：把不常用的页写到磁盘（swap），或丢掉能从文件重读的页。

缺页有轻重之分：只需分配或改映射的很快（minor）；要读磁盘的慢几个数量级（major）。内存紧张时频繁换进换出，系统几乎不干正事，叫 thrashing。

### 看懂内存数字

虚拟内存大小（VSZ）是申请过的地址范围；常驻内存（RSS, resident set size）是当前真在物理内存里的部分。共享库在多个进程的 RSS 里重复计算，所以把各进程 RSS 相加会偏大。

### 走一遍一次写入

进程执行 `buf[5000] = 1`，`buf` 是刚申请的 1 MB，假设起始虚拟地址是 `0x100000`（按页对齐）：

1. 目标地址是 `0x100000 + 5000`。一页 4096 字节，所以它在第 2 页（从 1 数起），页内偏移 5000 − 4096 = 904。
2. CPU 用虚拟页号查 TLB，没有；硬件再逐级查页表，发现这一项还没指向任何页框。
3. 触发缺页异常，进入内核。内核查这个进程的地址区域记录：这个地址在刚才申请的范围内，且允许写。于是分配一个页框、清零、填好页表项。
4. 返回用户态，**重新执行同一条写指令**。这次翻译成功，结果进 TLB。

如果第 3 步发现地址不在任何区域里，或者是往只读页写（且不是写时复制的情况），内核就向进程发信号，你看到的是 segmentation fault。所以缺页不等于出错：它是正常的分配手段，段错误才是“这个地址你不该碰”。

整个过程中应用代码完全不知情，只是这一次写比下一次写慢得多。做性能测试时第一轮偏慢，缺页是原因之一。

## 取舍

| 得到 | 付出 |
|---|---|
| 进程隔离与权限保护 | 每次访问要翻译，靠 TLB 弥补 |
| 无外部碎片，按需分配 | 页内浪费；页表本身占内存 |
| 可以超额承诺内存 | 真用到时可能没有，进程被杀 |

用更大的页（huge page，如 2 MB）能让 TLB 覆盖更多内存，代价是分配和回收更不灵活。

## 工业应用

- **OOM（out of memory）killer**：内存实在回收不出来时，[Linux 选一个进程杀掉](https://github.com/torvalds/linux/blob/master/Documentation/admin-guide/mm/concepts.rst)。PostgreSQL 文档专门讨论了[如何调整 overcommit，避免数据库进程被杀](https://github.com/postgres/postgres/blob/REL_17_STABLE/doc/src/sgml/runtime.sgml)。
- **容器内存上限**：cgroup 的 [`memory.max` 到顶且回收不下来时，在组内触发 OOM killer](https://github.com/torvalds/linux/blob/master/Documentation/admin-guide/cgroup-v2.rst)。宿主机还很空，容器照样被杀，见[容器与隔离](containers-isolation.md)。
- **数据库缓冲池**：和虚拟内存一样是“页 + 缓存 + 淘汰”，但数据库要自己控制何时写盘，见[缓冲池](buffer-pool.md)。

## 理解检查

1. 两个进程打印出同一个地址 `0x5000`，里面的值不同，可能吗？
   答：可能。各有各的页表，同一虚拟地址指向不同物理页。
2. 程序申请 8 GB 成功，RSS 只有几 MB，为什么？
   答：按需分页，没写过的页还没有物理页框。
3. 链表和数组元素个数相同，遍历为什么常常差很多？
   答：数组连续，一页和一个 cache line 能用很多次；链表节点分散，TLB 和缓存落空多。
4. 换场景：服务在容器里每隔几小时“无故”重启，日志里没有异常。怎么查？
   答：看退出原因是否 OOMKilled、内核日志和 cgroup 的 OOM 计数；再看 RSS 是否持续增长（见[栈、堆与垃圾回收](stack-heap-gc.md)里的泄漏）。

## 练习

在 Linux 上写脚本：`mmap` 申请 256 MB 匿名内存，分别在申请后、每页写一个字节后读取 `/proc/self/status` 的 `VmSize` 和 `VmRSS`。完成标准：能解释为什么第一步只有 VmSize 增加。
