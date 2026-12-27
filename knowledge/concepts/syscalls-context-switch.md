---
slug: syscalls-context-switch
title: System Calls and Context Switch
zh: 系统调用与上下文切换
kind: lesson
short: 程序请内核代办事情的入口，以及 CPU 从一个线程换到另一个线程时要做的保存和恢复
importance: useful
difficulty: 2
depth: L2
depth_why: 能解释为什么缓冲和批量能提速，区分系统调用和上下文切换各自的开销
prerequisites: [processes-and-threads]
related: [cpu-scheduling, io-models, file-system]
capabilities: [CAP-12]
refs: [RES-GEN-10]
sources:
  - https://man7.org/linux/man-pages/man7/vdso.7.html
  - https://github.com/mkerrisk/man-pages/blob/master/man7/futex.7
checked: 2026-12-27
---

## 是什么

你的代码跑在 CPU 的**用户态**（user mode），不能直接碰磁盘、网卡或别人的内存。需要时它向**内核**（操作系统的核心部分，跑在权限更高的内核态）提出请求，这个请求入口叫**系统调用**（system call）：`read`、`write`、`open`、`fork` 都是。

**上下文切换**（context switch）是另一件事：CPU 停下线程 A，保存它的寄存器等执行现场，恢复线程 B 的现场继续跑。

## 为什么需要

同事写了个复制文件的脚本，每次读 1 个字节、写 1 个字节。复制 1 MB 的文件要发起约 200 万次系统调用。改成每次 64 KB，只要三十几次。数据量一样，快慢能差出几个数量级。原因是每次系统调用都有一笔与数据量无关的固定开销。

## 最简单的办法

让程序直接操作硬件：要写磁盘就自己写控制器。没有任何中间层，也就没有开销。早期单任务系统差不多就是这样。

## 它哪里不够

一台机器上同时跑很多程序时，任何一个程序写错或心怀恶意，就能覆盖别人的文件、读别人的密码，或者进入死循环再也不交出 CPU。

所以需要硬件配合划出两个权限级别：应用只能做“安全”的指令；碰硬件必须进内核，由内核检查权限后代办。另外内核靠**时钟中断**定期拿回 CPU，即使程序不配合。

## 怎么工作

一次 `read(fd, buf, n)`：

```mermaid
sequenceDiagram
  participant U as 用户态程序
  participant K as 内核
  U->>K: 陷入指令（系统调用号、参数）
  K->>K: 检查 fd 和缓冲区是否合法
  alt 数据已在内存
    K-->>U: 复制后返回
  else 数据还在磁盘
    K->>K: 线程睡眠，换别的线程跑
    K-->>U: 磁盘完成后唤醒，返回数据
  end
```

两种情况要分开：

- **数据已经在内存**（见[文件系统与页缓存](file-system.md)）：进内核、复制、返回。同一个线程，没有发生线程切换。
- **要等**：线程进入睡眠，内核换别的线程上 CPU。这才是上下文切换。时间片用完被时钟中断抢占，也会切换。

切换的开销有两部分。直接部分是保存和恢复现场、运行调度代码。间接部分常常更大：新线程要用的数据不在 CPU cache 里，换进程时地址翻译缓存（TLB，见[虚拟内存](virtual-memory.md)）也会部分或全部失效，接下来一段时间都跑得慢。具体数值随硬件和内核差别很大，要自己测。

### 减少次数：缓冲

下面数一数读同一个 64 KB 文件要调用多少次 `os.read`（它直接对应系统调用）。

```python
import os, tempfile

fd, path = tempfile.mkstemp()
os.write(fd, b"x" * 65536)
os.close(fd)

for size in (1, 512, 65536):
    fd = os.open(path, os.O_RDONLY)
    calls = 0
    while True:
        calls += 1
        if not os.read(fd, size):
            break
    os.close(fd)
    print(f"每次 {size:>5} 字节: {calls} 次 read")
os.remove(path)
```

输出（最后一次调用返回空，表示读完）：

```text
每次     1 字节: 65537 次 read
每次   512 字节: 129 次 read
每次 65536 字节: 2 次 read
```

Python 的 `open()` 默认带缓冲，C 的 `stdio` 也一样：你一个字节一个字节地读，库在背后整块地向内核要。同样的思路出现在批量插入数据库、网络请求合并里：**固定开销摊到更多数据上**。

## 取舍

| 做法 | 得到 | 付出 |
|---|---|---|
| 大缓冲区 | 系统调用少 | 占内存；写缓冲里的数据崩溃时会丢 |
| 更多线程 | 写法直观，等待时自动让出 CPU | 切换和缓存失效变多 |
| [事件循环](io-models.md) | 很少切换线程 | 代码要拆成不阻塞的小段 |

缓冲带来的丢数据问题在 [fsync 与持久化](fsync-durability.md)里展开。

## 工业应用

- **vDSO**（virtual dynamic shared object，内核映射进每个进程的一小段代码）：有些系统调用调得太频繁，开销会主导性能，Linux 用它[让这类调用在用户态完成](https://man7.org/linux/man-pages/man7/vdso.7.html)，取当前时间是典型例子。
- **futex**（fast userspace mutex）：Linux 的锁原语。[没有竞争时全程在用户态用原子指令完成，有竞争才进内核](https://github.com/mkerrisk/man-pages/blob/master/man7/futex.7)。所以一把没人抢的锁很便宜。
- **数据库**：批量提交把很多事务的刷盘合成一次，见[预写日志](write-ahead-log.md)。

## 理解检查

1. 一次系统调用是否一定伴随一次线程上下文切换？
   答：不一定。只是进出内核的话仍是同一线程；要等待或时间片用完才换线程。
2. 一个服务开了 2000 个线程，CPU 使用率很高但吞吐很低，你会怀疑什么、看什么？
   答：切换过多和缓存失效、锁竞争。看每秒上下文切换次数（Linux 上如 `vmstat`、`pidstat -w`）以及线程都在等什么。
3. 换场景：应用每写一条日志就做一次网络请求发给日志服务，怎么改？代价是什么？
   答：在内存里攒一批或隔一小段时间发一次。代价是进程崩溃时缓冲中的日志丢失，延迟也略增。

## 练习

在 Linux 上用 `strace -c` 运行上面三种读法（各写成单独脚本），比较 `read` 的调用次数和总耗时。完成标准：能解释次数与脚本打印值的差别（解释器启动本身也会读很多文件）。
