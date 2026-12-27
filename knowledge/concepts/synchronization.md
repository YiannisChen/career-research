---
slug: synchronization
title: Synchronization
zh: 互斥锁、条件变量与竞态
kind: lesson
short: 用锁让一段操作不被打断，用条件变量让线程等到某个条件成立
importance: core
difficulty: 2
depth: L3
depth_why: 能看出代码里的竞态，正确使用锁和条件变量，并写出能稳定复现问题的测试
prerequisites: [processes-and-threads]
related: [os-deadlock, locks, isolation-levels, leader-lease-fencing]
capabilities: [CAP-12, CAP-05]
refs: [RES-GEN-10]
sources:
  - https://github.com/python/cpython/blob/3.13/Doc/library/threading.rst
  - https://github.com/mkerrisk/man-pages/blob/master/man7/futex.7
checked: 2026-12-27
---

## 是什么

**竞态**（race condition）：结果取决于几个线程恰好以什么顺序执行。**互斥锁**（mutex, mutual exclusion lock）保证同一时刻只有一个线程进入某段代码，这段代码叫**临界区**。**条件变量**（condition variable）让线程睡下去，直到别人通知它“情况变了”。

## 为什么需要

只剩 1 张票。两个请求线程同时到达，各自执行：

```text
if 库存 > 0:
    库存 = 库存 - 1
    出票
```

线程 A 检查到库存是 1，还没来得及减，线程 B 也检查到 1。两张票卖出去了。

毛病在于：**检查和修改是两步，中间别人能插进来**。连 `count += 1` 也是读、加、写三步。

## 最简单的办法

什么都不加，指望“这两步很快，不会那么巧”。

## 它哪里不够

单机每秒几千个请求时，“很巧”的事每天都会发生。而且竞态平时测不出来，出错时没有报错，只是数字悄悄不对。

下面用 `Barrier`（让两个线程都到齐才继续）把那个巧合**强制**造出来，这样每次运行都能复现：

```python
import threading

def sell(lock=None):
    stock, sold = [1], []
    both_checked = threading.Barrier(2)

    def buy(name):
        if lock:
            with lock:
                if stock[0] > 0:
                    stock[0] -= 1
                    sold.append(name)
        else:
            ok = stock[0] > 0
            both_checked.wait()          # 两人都检查完才往下
            if ok:
                stock[0] -= 1
                sold.append(name)

    ts = [threading.Thread(target=buy, args=(n,)) for n in "AB"]
    for t in ts: t.start()
    for t in ts: t.join()
    return stock[0], len(sold)

print("不加锁 (剩余, 卖出):", sell())
print("加锁   (剩余, 卖出):", sell(threading.Lock()))
```

输出：

```text
不加锁 (剩余, 卖出): (-1, 2)
加锁   (剩余, 卖出): (0, 1)
```

## 怎么工作

### 互斥锁

拿到锁的线程进入临界区，其他线程在门口等，出来时释放。`with lock:` 保证即使抛异常也会释放。

两个要点：

- **锁保护的是数据的某条规则**（库存不能为负），不是某一行代码。所有读写这份数据的地方都要用同一把锁，漏一处就等于没加。
- **检查和修改要在同一次加锁里**。分别给“查”和“减”各加一次锁，问题原样存在。

锁底下靠 CPU 的原子指令（比如 compare-and-swap：只有当前值等于预期值才改写）。Linux 上[无竞争时不进内核，有竞争才让内核安排睡眠和唤醒](https://github.com/mkerrisk/man-pages/blob/master/man7/futex.7)。

### 条件变量：等一件事发生

消费者线程要从队列取任务，队列空时怎么办？循环检查会白烧 CPU；睡固定时间又会反应迟钝。

条件变量的做法：持有锁时发现条件不满足，就 `wait()`。它**原子地**释放锁并睡眠，被唤醒后重新拿到锁才返回。

```python
import threading
from collections import deque

cond, q, got = threading.Condition(), deque(), []

def consumer():
    while True:
        with cond:
            while not q:              # 用 while，不用 if
                cond.wait()
            item = q.popleft()
        if item is None:
            return
        got.append(item)

c = threading.Thread(target=consumer)
c.start()
for item in [1, 2, 3, None]:
    with cond:
        q.append(item)
        cond.notify()
c.join()
print(got)
```

输出 `[1, 2, 3]`。

为什么必须用 `while`？醒来到重新拿到锁之间，别的消费者可能已经把东西取走了；有些系统还允许无缘无故的唤醒。Python 提供的 [`Condition.wait_for(条件)`](https://github.com/python/cpython/blob/3.13/Doc/library/threading.rst) 会替你循环检查。实际项目里，生产者消费者直接用 `queue.Queue` 就好，它内部已经做了这些。

### GIL 不能替你加锁

CPython 的 GIL 让同一时刻只有一个线程执行 Python 字节码（见[线程、进程与 GIL](python-concurrency-gil.md)），但线程可以在任意两步之间被切走。上面“查了再减”的问题照样发生。

### 怎样找出代码里的竞态

读代码时按三步走，不靠运气：

1. **列出共享且会变的东西**：全局变量、对象属性、缓存字典、文件。只读的和线程自己局部的可以划掉。
2. **给每一项写出必须一直成立的规则**，例如“库存 ≥ 0”“`总额 = 各账户之和`”“同一个 key 只初始化一次”。
3. **找出暂时破坏规则或依赖旧读数的那几行**，检查它们是否整段处在同一把锁里。

一个常见的漏网例子是“缓存里没有就创建”：

```python no-run
if key not in cache:            # 两个线程可能同时通过
    cache[key] = load(key)      # 于是加载两次，后写的覆盖先写的
```

单个字典操作不会把字典弄坏，出错的是“检查 + 写入”这个组合。修法是整段加锁；如果 `load` 很慢，又不想持锁等它，可以在锁里只放一个“正在加载”的占位对象，其他线程等这个占位对象完成。

写测试时，像上面那样用 `Barrier` 或 `Event` 把线程停在可疑的两步之间，比循环跑一万次可靠得多。

## 取舍

| 选择 | 得到 | 付出 |
|---|---|---|
| 一把大锁 | 简单，不易出错 | 本可并行的操作排队 |
| 很多细锁 | 并行度高 | 容易漏锁，容易[死锁](os-deadlock.md) |
| 原子操作 | 快，无需阻塞 | 只适合单个值的简单更新 |
| 不共享，用队列传消息 | 从根上避开大部分竞态 | 要复制数据，流程要改写 |

经验做法：临界区里只做内存操作，不要持锁去调网络或读磁盘，否则所有人跟着慢。

## 工业应用

同一个形状的问题在别的层面反复出现，解法对应：

- **数据库**：两个事务都读到库存 1。靠行锁、条件更新 `UPDATE ... WHERE stock > 0` 或更高的[隔离级别](isolation-levels.md)，见[锁与两阶段锁](locks.md)、[乐观并发控制](optimistic-concurrency-control.md)。
- **多台机器**：进程内的锁管不到别的机器。分布式锁还要处理持锁者卡住后租约过期，见[租约与 fencing token](leader-lease-fencing.md)。
- **asyncio**：单线程，但每个 `await` 都是别的任务插进来的机会，跨 `await` 的“查了再改”同样是竞态，见 [asyncio](python-asyncio.md)。

## 理解检查

1. 给读库存和写库存分别加同一把锁，能解决超卖吗？
   答：不能。两次加锁之间别人仍能插入，检查和修改必须在一次持锁里完成。
2. 条件变量的 `wait()` 为什么要同时释放锁？
   答：不释放的话，能让条件成立的线程拿不到锁，大家永远等下去。
3. 为什么“跑了一万次测试都没出错”不能说明没有竞态？
   答：出错依赖特定交错，测试环境可能几乎碰不到。要靠分析共享数据，或像上面那样强制交错。
4. 换场景：两台应用服务器跑同样的代码，用 `threading.Lock` 防止重复发优惠券，够吗？
   答：不够，两个进程各有各的锁。应让数据库用唯一约束或条件写入来保证。

## 练习

实现一个有容量上限的阻塞队列：`put` 在满时等待，`get` 在空时等待，只用 `threading.Condition` 和 `deque`。完成标准：3 个生产者、3 个消费者传 3000 个编号，每个恰好收到一次；容量设为 1 也能结束；把 `while` 改成 `if` 后能说出哪种交错会出错。

## 深入：读写锁、信号量与内存顺序

读写锁允许多个读者同时进入、写者独占；信号量（semaphore）限制同时进入的人数，常用来限制并发请求数。无锁数据结构还要考虑编译器和 CPU 重排内存读写，这部分见 [OSTEP](https://pages.cs.wisc.edu/~remzi/OSTEP/) 并发章节及所用语言的内存模型文档。
