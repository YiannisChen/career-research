---
slug: os-deadlock
title: Deadlock
zh: 死锁
kind: lesson
short: 几个执行者各自拿着一部分资源、又等着对方手里的资源，谁都无法前进
importance: useful
difficulty: 2
depth: L2
depth_why: 能画出等待关系找到环，并说出用固定加锁顺序、超时或检测回滚来处理
prerequisites: [synchronization]
related: [locks, two-phase-commit]
capabilities: [CAP-12]
refs: [RES-GEN-10]
sources:
  - https://github.com/postgres/postgres/blob/REL_17_STABLE/doc/src/sgml/mvcc.sgml
  - https://github.com/mysql/mysql-server/blob/trunk/storage/innobase/lock/lock0wait.cc
checked: 2026-12-27
---

## 是什么

**死锁**（deadlock）是一圈互相等待：A 拿着锁 1 等锁 2，B 拿着锁 2 等锁 1。没有外力的话，永远停在这里。

## 为什么需要

转账函数为了安全，先锁转出账户，再锁转入账户。某一刻同时发生“甲转给乙”和“乙转给甲”。第一个线程锁住甲，第二个锁住乙，然后各自去拿对方那把。两个请求永远不返回；之后所有涉及甲或乙的请求也跟着堵住，线程池慢慢耗尽。CPU 占用很低，服务却“卡死了”。

## 最简单的办法

整个系统只用**一把**[锁](synchronization.md)。只有一把锁就不可能互相等。

## 它哪里不够

丙转给丁本来和甲乙毫无关系，也要排队。所以要按账户分锁，而一旦一个操作需要两把以上的锁，死锁就可能出现。

## 怎么工作

死锁需要四个条件同时成立，打破任意一个就不会发生：

| 条件 | 含义 | 打破它的办法 |
|---|---|---|
| 互斥 | 资源一次只给一个人 | 改用不可变数据或复制 |
| 持有并等待 | 拿着一个又去要另一个 | 一次性全部申请 |
| 不可抢占 | 别人不能拿走你手里的 | 超时后自己放弃，或强制回滚 |
| 循环等待 | 等待关系成环 | 所有人按同一顺序加锁 |

实践中最常用的是最后一行。下面先用 `Barrier` 强制造出“各拿一把”的局面（用非阻塞尝试，这样程序不会真的挂住），再按账户编号排序加锁：

```python
import threading

locks = {1: threading.Lock(), 2: threading.Lock()}
both = threading.Barrier(2)
result = {}

def naive(name, src, dst):
    with locks[src]:
        both.wait()                                   # 两人都拿到第一把
        ok = locks[dst].acquire(blocking=False)
        result[name] = "拿到" if ok else "要永远等下去"
        both.wait()                                   # 都试完才释放

def ordered(name, src, dst):
    first, second = sorted([src, dst])
    with locks[first], locks[second]:
        result[name] = "完成"

for f in (naive, ordered):
    result.clear()
    ts = [threading.Thread(target=f, args=("甲→乙", 1, 2)),
          threading.Thread(target=f, args=("乙→甲", 2, 1))]
    for t in ts: t.start()
    for t in ts: t.join()
    print(f.__name__, sorted(result.items()))
```

输出：

```text
naive [('乙→甲', '要永远等下去'), ('甲→乙', '要永远等下去')]
ordered [('乙→甲', '完成'), ('甲→乙', '完成')]
```

排序之后，两个线程都先抢 1 号锁，抢不到的人手里什么都没有，环就形成不了。

另一条路是**事后发现**：维护一张“谁在等谁”的图（wait-for graph），定期或在开始等待时找环（就是[图遍历](graph-traversal.md)找回路），找到就让其中一个放弃。

### 在图上看一次

“T1 等 T2 持有的锁”记成 T1 → T2。三个事务的情形：T1 → T2、T2 → T3、T3 → T1，沿箭头走能回到出发点，就是死锁。中止环上任意一个（比如 T3），释放它的锁，T2 就能继续，接着是 T1。如果只有 T1 → T2 → T3，没有回边，那只是排队：T3 做完大家依次前进。区分“慢”和“死锁”，看的就是等待图里有没有环。

还有两个容易混的现象：**活锁**是大家都在动（放弃、重试、又撞上），但没有进展；**饥饿**是系统整体在前进，某个线程却一直轮不到。

## 取舍

| 策略 | 优点 | 缺点 |
|---|---|---|
| 固定顺序 | 从根上预防，无运行时开销 | 要事先知道会用哪些锁，靠全员遵守 |
| 超时放弃 | 简单，也能应付别的卡住 | 超时值难定；重试可能反复相撞（活锁），要加随机[退避](retries-backoff.md) |
| 检测并回滚 | 不需要预先知道顺序 | 需要能撤销做到一半的事 |

数据库能选第三种，是因为事务本来就能回滚。普通线程做到一半的内存修改没法自动撤销，所以应用代码多靠固定顺序。

## 工业应用

- **PostgreSQL**：[自动检测死锁，中止其中一个事务](https://github.com/postgres/postgres/blob/REL_17_STABLE/doc/src/sgml/mvcc.sgml)；文档提醒不要依赖具体哪个会被中止。
- **MySQL InnoDB**：源码里，被选为 [deadlock victim 的事务收到 `DB_DEADLOCK` 错误并回滚](https://github.com/mysql/mysql-server/blob/trunk/storage/innobase/lock/lock0wait.cc)。所以应用要能**重试整个事务**，这又要求它是[幂等](idempotency.md)的。
- 数据库里的锁类型与两阶段锁见[锁、两阶段锁与死锁](locks.md)。

## 理解检查

1. 死锁时 CPU 占用通常高还是低？怎么定位？
   答：低，线程都在睡眠。抓线程栈（Python 可用 `faulthandler` 或 `py-spy dump`），看谁停在加锁处、持有什么。
2. 只有一把不可重入的锁，可能死锁吗？
   答：可能。同一线程拿着它又去拿一次，就是等自己。`threading.Lock` 如此，`RLock` 可重入。
3. 换场景：线程池大小为 4，每个任务提交一个子任务到同一个池并等结果。4 个父任务同时运行会怎样？
   答：死锁。父任务占满所有线程并等子任务，子任务没有线程可跑。资源是“线程名额”，同样成环。

## 练习

写一个 `find_cycle(waits)`，输入是“事务 → 它在等的事务列表”的字典，返回一个环或 `None`。完成标准：无环、自环、两节点环、带尾巴的长环四种输入都答对。
