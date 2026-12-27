---
slug: python-concurrency-gil
title: Threads, Processes and the GIL
zh: 线程、进程与 GIL
kind: lesson
short: 默认的 CPython 同一时刻只让一个线程执行字节码，所以线程适合等 I/O，纯 Python 计算要靠多进程等办法
importance: core
difficulty: 3
depth: L3
depth_why: 能按任务类型选线程、进程或协程，能指出竞态并用锁修好，不把 GIL 当线程安全保证
prerequisites: [processes-and-threads]
related: [synchronization, python-asyncio]
capabilities: [CAP-05]
refs: []
sources:
  - https://docs.python.org/3/howto/free-threading-python.html
  - https://fastapi.tiangolo.com/async/
checked: 2026-12-27
---

## 是什么

一个[进程](processes-and-threads.md)里可以开多个线程，它们共享内存。**CPython**（最常用的 Python 解释器实现）默认带一把**全局解释器锁**（Global Interpreter Lock，GIL）：任一时刻只有持有它的线程能执行 Python 字节码。

## 为什么需要

两个任务，各想提速到原来的几分之一：

- A：下载 100 个网页，每个 200 毫秒，几乎全在等网络。
- B：给 100 张图算特征，纯 Python 循环，每张 200 毫秒，一直占着 CPU。

串行都要 20 秒。机器有 8 个核。

## 最简单的办法

都开 8 个线程。

## 它哪里不够

A 从 20 秒降到约 100 ÷ 8 × 0.2 ≈ 2.6 秒。B 在默认 CPython 上仍是约 20 秒，还可能更慢一点，因为 8 个线程轮流抢同一把锁。

原因：线程在**等 I/O**（网络、磁盘）时会释放 GIL，别的线程可以跑；做纯 Python 计算时必须持有它。所以先问任务是 **I/O 密集**还是 **CPU 密集**。

## 怎么工作

### GIL 从哪来

CPython 用引用计数管理内存：每个对象记着有多少处引用它。多个线程同时改计数会算错。一把全局锁最简单地保护了解释器内部状态，单线程也不用付细粒度加锁的开销。代价是多核上纯 Python 代码并行不起来。

```mermaid
sequenceDiagram
  participant T1 as 线程 1
  participant G as GIL
  participant T2 as 线程 2
  T1->>G: 持有，执行字节码
  T1->>G: 发起网络请求，释放
  T2->>G: 拿到锁，执行
  T1->>G: 数据到达，重新排队
```

用 C 写的扩展在长时间计算时可以主动释放 GIL，所以很多数值库的计算能和其他线程并行。

### I/O 密集：线程池

下面用 `sleep` 模拟等网络（它同样释放 GIL），并记录同时在等的任务数：

```python
from concurrent.futures import ThreadPoolExecutor
import threading, time

lock = threading.Lock()
active = peak = 0

def download(i):
    global active, peak
    with lock:
        active += 1
        peak = max(peak, active)
    time.sleep(0.05)
    with lock:
        active -= 1
    return i * i

with ThreadPoolExecutor(max_workers=8) as pool:
    results = list(pool.map(download, range(16)))
print(results[:5], peak)
```

输出是 `[0, 1, 4, 9, 16] 8`：8 个等待重叠在一起，结果仍按输入顺序返回。

### GIL 不保证你的代码线程安全

`count += 1` 是“读、加、写”多步，线程可能在中间被切走。下面用 `Barrier` 强制两个线程都读完再写，让丢更新必然发生：

```python
import threading

count = 0
barrier = threading.Barrier(2)

def unsafe():
    global count
    old = count
    barrier.wait()          # 两个线程都读到旧值
    count = old + 1

ts = [threading.Thread(target=unsafe) for _ in range(2)]
for t in ts: t.start()
for t in ts: t.join()
print("unsafe", count)

count = 0
lock = threading.Lock()

def safe():
    global count
    with lock:
        count += 1

ts = [threading.Thread(target=safe) for _ in range(100)]
for t in ts: t.start()
for t in ts: t.join()
print("safe", count)
```

输出是 `unsafe 1` 和 `safe 100`。GIL 保护的是解释器，不是你的“检查后再执行”。锁、条件变量和死锁见[互斥与同步](synchronization.md)；线程间传数据优先用 `queue.Queue`。

### CPU 密集：多进程

每个进程有自己的解释器和 GIL，能真正占满多个核：`ProcessPoolExecutor` 接口和线程池相同。代价：启动慢、内存各一份、参数和结果要**序列化**（pickle，把对象转成字节）传递，任务函数要能被子进程导入。

```python no-run
from concurrent.futures import ProcessPoolExecutor

def work(n):
    return sum(i * i for i in range(n))

if __name__ == "__main__":
    with ProcessPoolExecutor() as pool:
        print(list(pool.map(work, [10_000_000] * 8)))
```

任务太小时，传递开销会超过收益，要成批提交。

怎么估算线程数？若每个任务 190 毫秒在等、10 毫秒在算，一个线程只有 5% 时间需要 GIL，约 20 个线程就能让它一直有活干，再多只会排队。这是忽略切换开销和下游容量的粗估，实际值靠压测决定。

### free-threaded 构建

从 3.13 起，CPython 提供[关掉 GIL 的 free threading 构建](https://docs.python.org/3/howto/free-threading-python.html)。默认构建仍带 GIL；一些扩展模块还不支持，导入时可能重新打开 GIL。在这种构建下线程能并行算，竞态也更容易暴露。不要假设运行环境用的是它。

## 取舍

| 办法 | 适合 | 代价 |
|---|---|---|
| 线程 | 几十到几百个阻塞 I/O，现成的同步库 | 共享状态要加锁 |
| 多进程 | 纯 Python 计算 | 内存与序列化开销 |
| [asyncio](python-asyncio.md) | 大量连接同时等待 | 整条链路要用异步库 |
| 向量化或原生扩展 | 数值计算 | 要改写法 |

先测量哪里慢再选，见[性能测量](benchmarking.md)。加速上限受串行部分限制。

## 工业应用

- **FastAPI**：普通 `def` 的处理函数[放到线程池执行](https://fastapi.tiangolo.com/async/)，阻塞调用不会卡住事件循环。
- **官方建议**：即使在 free threading 下也[用 `threading.Lock` 等显式同步，不依赖内置类型的内部锁](https://docs.python.org/3/howto/free-threading-python.html)。
- **跨机器**：进程内的锁管不到第二个副本。多实例服务要靠数据库[事务与锁](locks.md)或带 [fencing token 的租约](leader-lease-fencing.md)。

## 理解检查

1. 8 核机器上纯 Python 计算开 8 个线程，默认构建下能快多少？
   答：基本不快。同一时刻只有一个线程在执行字节码。
2. 既然有 GIL，为什么 `if key not in d: d[key] = create()` 仍有问题？
   答：检查和写入之间可能切换线程，两个线程都执行 `create()`。整段要加锁。
3. 线程池开到 10000 有什么问题？
   答：每个线程占内存、切换有开销，下游也会被打垮。连接多时用 asyncio，并限制并发数。
4. （换场景）服务每个请求先调外部接口（300 毫秒），再做 200 毫秒纯 Python 计算。单进程多线程时吞吐瓶颈在哪？
   答：计算部分。它要独占 GIL，每个进程每秒最多约 5 个请求。开多个进程，或把计算移到任务队列的工作进程。

## 练习

写两个任务（`sleep` 模拟 I/O；纯循环模拟计算），分别用串行、8 线程、8 进程跑。完成标准：给出 6 个耗时、机器核数和 Python 版本，并用 GIL 解释每个数字；先写预测再运行。
