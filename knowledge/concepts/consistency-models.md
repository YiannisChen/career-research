---
slug: consistency-models
title: Consistency Models
zh: 一致性模型
kind: lesson
short: 有多份副本时，系统对“读能看到哪些写”作出的约定
importance: core
difficulty: 3
depth: L2
depth_why: 能把一个读到旧数据的现象对应到缺失的保证，并为功能选合适强度
prerequisites: [partial-failure]
related: [quorum, cap-pacelc, replication, isolation-levels]
capabilities: [CAP-12, CAP-06]
refs: [RES-GEN-11]
sources:
  - https://jepsen.io/consistency/models
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html
  - https://etcd.io/docs/v3.5/learning/api_guarantees/
checked: 2026-12-27
---

## 是什么

数据存了好几份副本。一致性模型（consistency model）是系统和使用者之间的约定：**一次读，可能返回哪些值。** 约定越强，程序越好写，系统要付的代价越大。

## 为什么需要

论坛用一主两从：写进主库，读从副本，见[复制与读副本](replication.md)。副本落后主库大约 200 毫秒。三个真实会遇到的现象：

1. 小王发帖后立刻刷新，帖子不见了。
2. 小李刷新看到 5 条回复，再刷新只剩 4 条（这次打到了更慢的副本）。
3. 有人先看到回答，后看到它回答的那个问题。

这三个不是同一种毛病，修法和代价也不同。

## 最简单的办法

希望系统“表现得像只有一份数据”：写一旦完成，之后任何人任何地方都读到它。这个保证叫 **linearizability**（线性一致性）。

## 它哪里不够

想做到它，写在返回之前要让足够多的副本知道（或者读的时候去问足够多的副本）。代价是：

- 每次操作多一轮跨机器甚至跨地区的通信。
- 网络分区时，够不着多数的那一侧只能拒绝服务，见 [CAP 与 PACELC](cap-pacelc.md)。

论坛的点赞数晚 200 毫秒没人在乎。为它付强一致的价钱不划算。于是需要中间档。

## 怎么工作

从强到弱，每一档是在放弃什么。

| 模型 | 保证 | 仍可能看到 |
|---|---|---|
| Linearizability | 像单副本，且尊重真实时间先后 | 无异常 |
| Sequential | 所有人看到同一个操作顺序，各客户端自己的顺序保留 | 按真实时间看已经过时的值 |
| Causal | 有因果关系的写，所有人按因果顺序看到 | 无关的写顺序各异 |
| Eventual | 停止写入后，副本最终一致 | 期间几乎任何旧值 |

（这是简化的一条链；完整的关系图见 [Jepsen 的整理](https://jepsen.io/consistency/models)。）

还有几个只针对**单个用户会话**的保证，便宜而且直接治上面的病：

| 保证 | 治哪个现象 | 常见实现 |
|---|---|---|
| Read-your-writes（读到自己的写） | 现象 1 | 写后短时间读主库，或带着写入位置读 |
| Monotonic reads（读不倒退） | 现象 2 | 同一用户固定打到同一副本 |
| Consistent prefix / causal（因果不颠倒） | 现象 3 | 相关数据同分区，或副本按依赖顺序应用 |

### 用一段历史判断

线性一致的判断标准可以手工套用：每个操作有开始和结束时间，能否给每个操作在它的时间段内挑一个“生效瞬间”，使得按这些瞬间排成一列后，每次读都返回它前面最后一次写的值。

设 `x` 初值为 0：客户端 A 在第 1 到 5 秒写 `x=1`；B 在第 2 到 3 秒读到 1；C 在第 4 到 6 秒读到 0。C 的读开始于 B 的读结束之后。B 读到 1，说明写在第 3 秒前已生效；C 更晚却读到旧值 0，找不到任何合法排列，所以不是线性一致。如果 B 和 C 的读在时间上重叠，一个读到新值、一个读到旧值就是允许的。

### 为什么旧读会出现

```mermaid
sequenceDiagram
  participant U as 用户
  participant L as 主库
  participant F as 副本
  U->>L: 写帖子
  L-->>U: 成功
  U->>F: 读帖子列表
  F-->>U: 旧列表
  L->>F: 复制到达（晚了）
```

### 用版本号实现 read-your-writes

写成功时返回版本号，读时带上；副本没追到这个版本就不让它回答。

```python
class Replica:
    def __init__(self):
        self.version, self.data = 0, []

leader, follower = Replica(), Replica()

def write(post):
    leader.data.append(post)
    leader.version += 1
    return leader.version

def sync():
    follower.data, follower.version = list(leader.data), leader.version

def read(min_version=0):
    node = follower if follower.version >= min_version else leader
    return ("副本" if node is follower else "主库"), node.data

write("p1"); sync()
token = write("p2")              # 复制还没到
print("别人读:", read())
print("作者读:", read(token))
sync()
print("追上后作者读:", read(token))
```

实测输出：

```text
别人读: ('副本', ['p1'])
作者读: ('主库', ['p1', 'p2'])
追上后作者读: ('副本', ['p1', 'p2'])
```

只有作者在短时间内回主库，其他读流量仍由副本承担。

### 别和隔离级别混淆

[隔离级别](isolation-levels.md)说的是**多个事务**并发时互相看到什么；一致性模型说的是**副本**之间的可见性。两者是两根轴。同时要最强的两端（可串行化 + 线性一致）叫 strict serializability。ACID 里的 C 又是第三个意思（事务保持约束），见[事务与 ACID](transaction-acid.md)。

## 取舍

| 场景 | 够用的保证 |
|---|---|
| 账户扣款前查余额、抢最后一张票、选主 | Linearizable（并配合条件写或事务） |
| 发帖后自己能看到 | Read-your-writes |
| 评论与回复 | Causal |
| 点赞数、浏览量 | Eventual |

强一致的读只说明“读的那一刻是新的”。读完到写之间别人仍可能改，需要条件写或事务。

## 工业应用

- **DynamoDB**：[默认是最终一致读](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html)；可对表和本地二级索引设 `ConsistentRead` 做强一致读，全局二级索引只支持最终一致读。最终一致读的费用是强一致读的一半。
- **etcd**：[读默认 linearizable](https://etcd.io/docs/v3.5/learning/api_guarantees/)；可以选 `serializable` 读换更低延迟，但可能读到旧数据（这里的 serializable 是 etcd 的读模式名，和事务隔离级别同名不同义）。
- **缓存**：应用前面的[缓存](caching.md)也是一份副本，读到旧缓存是同一个问题。
- **Agent memory**：刚写入的记忆如果索引是异步更新的，下一步可能检索不到，属于 read-your-writes 问题（我推断，取决于具体实现）。

## 理解检查

1. 用户改了头像，自己看到新的，朋友半分钟后才看到。违反 read-your-writes 吗？
   答：不违反。该保证只约束作者自己的会话。
2. 副本固定分给每个用户能解决哪个现象，不能解决哪个？
   答：解决读倒退。不能保证读到自己刚写的（固定的那个副本可能还没追上）。
3. 为什么强一致读之后做“余额够就扣款”仍然可能超扣？
   答：两个请求都读到最新的 100，再各扣 80。需要把检查和写做成一步条件写或事务。
4. 换场景：商品搜索索引比数据库晚几秒。上架后卖家搜不到，怎么处理成本最低？
   答：卖家自己的“我的商品”页直接读数据库（读到自己的写），买家搜索继续走最终一致的索引。

## 练习

在上面代码里加第二个追得更慢的副本，让读随机打到两者，先复现“读倒退”，再用“每个会话记住见过的最大版本”修掉。完成标准：固定随机种子下，修复前能打印出版本下降，修复后 1000 次读版本单调不减。
