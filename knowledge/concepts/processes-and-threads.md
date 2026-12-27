---
slug: processes-and-threads
title: Processes and Threads
zh: 进程与线程
kind: lesson
short: 进程是带独立地址空间的运行中程序；线程是进程里的执行流，同进程的线程共享内存
importance: core
difficulty: 1
depth: L2
depth_why: 能说清两者共享什么、隔离什么，并为一个服务选多进程、多线程或事件循环
prerequisites: []
related: [syscalls-context-switch, synchronization, virtual-memory, io-models, python-concurrency-gil]
capabilities: [CAP-12]
refs: [RES-GEN-10]
sources:
  - https://man7.org/linux/man-pages/man7/pthreads.7.html
  - https://man7.org/linux/man-pages/man2/fork.2.html
  - https://github.com/postgres/postgres/blob/REL_17_STABLE/doc/src/sgml/start.sgml
checked: 2026-12-27
---

## 是什么

**程序**是磁盘上的一个文件。把它装进内存运行起来，就是一个**进程**（process）：操作系统给它一块自己的内存视图（地址空间）、一张打开文件的清单和一个编号。

**线程**（thread）是进程里“正在执行的那条线”：执行到哪条指令、当前的函数调用栈、CPU 寄存器里的值。一个进程至少有一个线程，也可以有很多个。它们跑同一份代码，看到同一份内存。

## 为什么需要

你写了一个 Web 服务。处理一个请求要 55 ms：其中 5 ms 是 CPU 在算，50 ms 是在等数据库返回。机器有 4 个 CPU 核。

如果一次只处理一个请求，每秒最多 1000 / 55 ≈ 18 个。更难受的是，这 55 ms 里有 50 ms CPU 什么都没干，另外 3 个核从头到尾闲着。第 100 个到达的用户要排队 5 秒多。

我们需要让很多件事“同时在进行中”：一个请求在等数据库时，CPU 去处理另一个。

## 最简单的办法

**一个进程，一个请求接一个请求地做。** 代码最好写，没有任何两件事会互相干扰。

第二简单的办法：同一个程序**启动很多份**，每份是一个进程，各接各的请求。Unix 上可以用 `fork()` 让一个进程复制出子进程。操作系统负责轮流让它们上 CPU（见 [CPU 调度](cpu-scheduling.md)）：某个进程在等数据库时就睡眠，CPU 让给别人。

## 它哪里不够

多进程已经解决了“一起进行”的问题，代价来自它的优点：**隔离**。

- 每个进程有自己的内存。启动 200 个进程，各自加载的配置、建立的缓存、维护的数据库连接都是 200 份。
- 进程之间想共享数据（比如一个内存里的计数器），要走专门的通道：管道、socket、共享内存，数据常常要序列化和复制。
- 创建进程比创建线程重。Linux 的 `fork()` 用了 copy-on-write（写时复制，见[虚拟内存](virtual-memory.md)），不会立刻复制全部内存，但[仍要复制页表并建立新的进程结构](https://man7.org/linux/man-pages/man2/fork.2.html)。

如果这 200 个任务本来就要读写同一批数据，隔离就成了负担。

## 怎么工作

### 线程：同一个地址空间里的多条执行流

按 POSIX（Unix 系统的接口标准）线程模型，同一进程的线程[共享全局内存（数据段和堆），每个线程有自己的栈](https://man7.org/linux/man-pages/man7/pthreads.7.html)，打开的文件描述符也是共享的。

```mermaid
flowchart TB
  subgraph P["进程：一个地址空间"]
    H["共享：代码、全局变量、堆、打开的文件"]
    T1["线程 1：栈 + 寄存器"]
    T2["线程 2：栈 + 寄存器"]
  end
  T1 --> H
  T2 --> H
```

所以线程之间传数据几乎没有成本：一个线程把对象放进列表，另一个直接就能读到。

下面的程序让子进程和线程分别改同一个列表。运行前先猜两行输出（需要 Linux 或 macOS，因为用了 `os.fork`）。

```python
import os, threading

data = ["原始"]

pid = os.fork()
if pid == 0:                      # 子进程
    data.append("子进程写的")
    os._exit(0)
os.waitpid(pid, 0)                # 父进程等子进程结束
print("fork 之后:", data)

t = threading.Thread(target=lambda: data.append("线程写的"))
t.start()
t.join()
print("线程之后:", data)
```

实际输出：

```text
fork 之后: ['原始']
线程之后: ['原始', '线程写的']
```

子进程改的是自己那份内存，父进程看不见；线程改的就是同一个列表。

### 共享的代价

- **竞态**：两个线程同时改一个变量，结果取决于谁先谁后，需要[锁和条件变量](synchronization.md)。
- **故障不隔离**：一个线程非法访问内存，整个进程崩溃，里面所有线程一起死。一个进程崩溃通常不带走别的进程。
- **线程也不是免费的**：每个线程要一段栈空间，切换要经过内核（见[系统调用与上下文切换](syscalls-context-switch.md)）。几十到几百个很常见；几万个连接时，通常改用[事件循环](io-models.md)。

### 并发和并行

**并发**（concurrency）是多件事都处在进行中，单核轮流做也算。**并行**（parallelism）是同一时刻真的有多件事在执行，需要多个核。

上面的服务大部分时间在等待，单核并发就能大幅提高吞吐。如果任务是纯计算（压缩图片），只有用到多个核才会变快。Python 在这里有个特殊限制：默认的 CPython 有 GIL（global interpreter lock，全局解释器锁），见[线程、进程与 GIL](python-concurrency-gil.md)。

## 取舍

| | 多进程 | 多线程 | 单线程事件循环 |
|---|---|---|---|
| 内存 | 各自一份 | 共享 | 共享，最省 |
| 交换数据 | 要走 IPC（进程间通信） | 直接读写内存 | 直接读写内存 |
| 一处崩溃 | 通常只影响一个进程 | 整个进程 | 整个进程 |
| 主要风险 | 资源开销大 | 竞态、死锁 | 一段慢代码卡住所有人 |
| 适合 | 要隔离、要用多核 | 任务共享数据、多在等待 | 海量多数时间空闲的连接 |

真实系统常混用：几个进程（用满多核、互相隔离），每个进程里跑线程池或事件循环。

## 工业应用

- **PostgreSQL** 为[每个客户端连接 fork 一个新的服务进程](https://github.com/postgres/postgres/blob/REL_17_STABLE/doc/src/sgml/start.sgml)。隔离好，但连接多了进程就多，所以应用侧通常要用[连接池](timeouts-connection-pool.md)。
- **Web 服务部署**：常见做法是按 CPU 核数起若干 worker 进程。具体默认值各框架不同，以所用服务器的文档为准。
- **容器**：[容器](containers-isolation.md)里跑的就是宿主机上的进程，只是被限制了能看到和能用的东西。

想系统读：[OSTEP](https://pages.cs.wisc.edu/~remzi/OSTEP/)（免费操作系统教材）的虚拟化与并发部分。

## 理解检查

1. 两个线程各自调用同一个函数，函数里的局部变量会互相覆盖吗？
   答：不会。局部变量在各自线程的栈上。但如果局部变量指向堆上的同一个对象，改对象内容仍会互相看到。
2. `fork` 之后父进程改了一个全局变量，子进程看到什么？
   答：看到 fork 那一刻的值。写时复制让两边在写入时分开。
3. 上面的服务如果改成纯 CPU 计算 55 ms，4 核机器上开 200 个线程能把吞吐提高到多少？
   答：上限约 4 × 1000 / 55 ≈ 72 个每秒，受核数限制；多出的线程只增加切换开销。（用默认 CPython 跑纯 Python 计算时还会被 GIL 限制在约一个核。）
4. 换场景：一个图片处理服务调用的第三方解码库偶尔会段错误。你会把解码放线程还是进程？
   答：进程。崩溃只带走 worker，主进程可以重启它并让请求失败或重试；放线程会拖垮整个服务。

## 练习

把上面的服务模型写成脚本：用 `time.sleep(0.05)` 代表等数据库，分别串行和用 `concurrent.futures.ThreadPoolExecutor(max_workers=20)` 处理 100 个任务，打印总耗时。完成标准：先算出预期值（串行约 5 秒，20 线程约 0.25 秒），实测与之接近；再把 `sleep` 换成纯计算循环，解释为什么提速消失。
