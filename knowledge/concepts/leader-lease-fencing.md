---
slug: leader-lease-fencing
title: Leases and Fencing Tokens
zh: 租约与 fencing token
kind: lesson
short: 带到期时间的独占权，加上递增编号让资源端拒绝过期持有者的写入
importance: core
difficulty: 3
depth: L3
depth_why: 能看出“拿锁后直接写”的漏洞，并在资源端用 token 或条件写修好
prerequisites: [clocks-ordering, partial-failure]
related: [consensus-raft, locks, failover, optimistic-concurrency-control]
capabilities: [CAP-05, CAP-12]
refs: [RES-GEN-08]
sources:
  - https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html
  - https://www.usenix.org/legacy/event/osdi06/tech/full_papers/burrows/burrows_html/
  - https://etcd.io/docs/v3.5/learning/api_guarantees/
  - https://www.kubernetes.io/docs/concepts/architecture/leases/
checked: 2026-12-27
---

## 是什么

**Lease**（租约）是一把会自动过期的锁：“接下来 10 秒你说了算，想继续就续约。” **Fencing token**（隔离令牌）是每次发租约时附带的一个只增不减的编号，让被保护的资源能认出过期的持有者。

## 为什么需要

每天要生成一次账单，为了容错部署了两个 worker，只能有一个在跑。或者：主从数据库里同一时刻只能有一个主。共同点是“同一时间只许一个人干”，而且干活的人**可能随时消失**。

## 最简单的办法

用一把分布式锁：在共享存储里放一条记录，抢到的干活，干完删掉。

## 它哪里不够

持锁的进程崩溃，记录永远留着，再没人能拿到锁。单机的[锁](synchronization.md)没这问题：进程死了锁跟着没了。跨机器时锁服务并不知道你死没死。

于是给锁加期限：10 秒不续约就作废。这就是租约。但它带来一个更隐蔽的漏洞：

```mermaid
sequenceDiagram
  participant A as Worker A
  participant L as 锁服务
  participant S as 存储
  participant B as Worker B
  A->>L: 获得租约
  Note over A: 停顿 15 秒
  Note over L: A 的租约过期
  B->>L: 获得租约
  B->>S: 写结果
  Note over A: 醒来，以为还持有
  A->>S: 写旧结果（覆盖 B）
```

停顿可能来自垃圾回收、虚拟机被挂起、缺页；请求也可能在网络里滞留很久才到。[Kleppmann 的文章](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html)详细讨论了这个例子。

在写之前“再检查一下租约”没有用：停顿可以发生在检查和写之间。**持有者无法可靠地知道自己是否仍持有。**

## 怎么工作

### 把检查放到资源那一侧

锁服务每次授予租约给一个更大的编号：A 得 33，B 得 34。写请求带着编号，存储记住见过的最大值，**拒绝更小的**。判断和写在存储内部一步完成，中间插不进停顿。

```python
import itertools

class LockService:
    def __init__(self):
        self.expires, self.counter = 0, itertools.count(33)
    def acquire(self, now, ttl=10):
        if now < self.expires:
            return None
        self.expires = now + ttl
        return next(self.counter)

class Storage:
    def __init__(self, fencing):
        self.fencing, self.max_token, self.value = fencing, 0, None
    def write(self, token, value):
        if self.fencing and token < self.max_token:
            return "拒绝"
        self.max_token, self.value = token, value
        return "接受"

for fencing in (False, True):
    lock, store = LockService(), Storage(fencing)
    a = lock.acquire(now=0)
    b = lock.acquire(now=15)        # A 停顿了 15 秒
    store.write(b, "B 的账单")
    late = store.write(a, "A 的旧账单")
    print(f"fencing={fencing}: token {a}/{b}, A 的迟到写被{late}, 最终={store.value}")
```

实测输出：

```text
fencing=False: token 33/34, A 的迟到写被接受, 最终=A 的旧账单
fencing=True: token 33/34, A 的迟到写被拒绝, 最终=B 的账单
```

注意 token 解决的是“谁更新”，不是“写几次”。同一个持有者因超时重发同一条写，token 相同会被接受，这种重复仍要靠操作本身幂等。

限制要看清：存储只拒绝“比见过的小”的编号。如果 A 的迟到写在 B **任何写之前**到达，仍会被接受。需要更严时，新持有者上任先用自己的 token 写一次（占位），之后旧的全被挡住。

在关系数据库里这就是一个条件更新：

```sql
UPDATE job SET result = ?, token = 34
WHERE id = ? AND token <= 34;   -- 影响 0 行说明自己已过期
```

和[乐观并发控制](optimistic-concurrency-control.md)的版本号是同一个思路。

### token 从哪里递增

编号必须跨锁服务自身的重启和换主仍然递增，否则新发的号可能比旧的小，资源端反而拒绝了合法持有者。用内存计数器不行；要么持久化并经[共识](consensus-raft.md)复制，要么直接借用现成的单调量，比如 Raft 的任期号、协调服务里记录的版本号。

### 租约本身怎么设

举个数字：期限 10 秒。worker 在本地时间 t=0 发出续约，服务端 0.2 秒后收到并从那时起算，服务端认为 t=10.2 到期。worker 应从 t=0 起算，并再留 1 秒余量，到 t=9 就停手。如果从“收到回应”的时刻起算，回应路上耽搁多久，它就多以为自己持有多久。

- 续约间隔要明显短于期限（例如期限 10 秒、每 3 秒续一次），容忍偶尔丢一次。
- 持有者按**自己发出续约请求的时刻**起算期限，并留余量，让自己比服务端更早认为过期。用单调时钟，见[时钟与事件顺序](clocks-ordering.md)。
- 租约服务本身不能是单点，通常跑在[共识](consensus-raft.md)之上。
- 期限短则接管快，但抖动时容易误切换；长则反之。

### 什么时候不需要这么严

如果两个人同时干只是浪费（重复算一份缓存），只用租约就够。如果会**损坏数据**（双主写库、重复扣款），必须有资源端的 fencing 或让操作本身[幂等](idempotency.md)。

## 取舍

| 办法 | 得到 | 付出 |
|---|---|---|
| 无期限锁 | 绝不会两人同时持有 | 持有者死了要人工处理 |
| 租约 | 自动接管 | 停顿时可能两人都以为持有 |
| 租约 + fencing | 过期者的写被挡住 | 资源端必须支持比较 token |
| 不用锁，靠条件写 | 最简单可靠 | 只适用于状态在一处的情况 |

## 工业应用

- **Google Chubby**：[锁持有者可以取得 sequencer](https://www.usenix.org/legacy/event/osdi06/tech/full_papers/burrows/burrows_html/)（含锁名和代次号），服务器据此拒绝过期请求；另有 lock-delay，对不支持校验的资源在持有者失联后延迟一段时间再放锁。
- **etcd**：提供 [lease](https://etcd.io/docs/v3.5/learning/api_guarantees/)，到期时间 TTL（Time To Live，存活时间）按墙上时间计，文档提醒要理解其语义才能正确实现锁。
- **Kubernetes**：用 [Lease 对象](https://www.kubernetes.io/docs/concepts/architecture/leases/)做节点心跳和组件的 leader election。
- **Agent 任务执行**：worker 领任务时带租约和递增的 attempt 号，回写结果时校验，避免“僵尸” worker 覆盖新结果，见[状态持久化与可靠执行](durable-execution.md)。

## 理解检查

1. 把租约从 10 秒加到 10 分钟能消除双写吗？
   答：不能，只降低概率，停顿或网络滞留仍可能更长；代价是故障接管要等 10 分钟。
2. 为什么 token 要由锁服务发，不能用持有者的时间戳？
   答：各机器时钟不一致，时间戳不保证后来者更大；需要单一来源的递增编号。
3. 资源是一个不支持条件写的第三方邮件 API，怎么办？
   答：fencing 无法实施。用业务幂等键（若支持），否则接受可能重复，缩小窗口并事后对账。
4. 换场景：故障切换后旧主库恢复，还在接连接。这是什么问题？
   答：同一个问题。需要让旧主的写被存储或复制层按更小的任期拒绝，或在切换前强制把它隔离。

## 练习

把上面的模拟改成两个线程抢同一个 SQLite 任务行，人为让其中一个停顿超过期限。完成标准：没有条件更新时能复现旧结果覆盖新结果；加上 `token` 条件后，旧线程得到“影响 0 行”并放弃。
