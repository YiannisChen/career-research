---
slug: message-queues
title: Message Queues
zh: 消息队列与投递语义
kind: lesson
short: 生产者把任务交给持久化的中间层，消费者稍后处理并确认，通常至少投递一次
importance: core
difficulty: 2
depth: L3
depth_why: 能写出正确确认、幂等、能处理毒消息的消费者，并从积压指标排错
prerequisites: [partial-failure, idempotency]
related: [saga-outbox, durable-execution, rate-limiting]
capabilities: [CAP-05, CAP-09]
refs: []
sources:
  - https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/AboutVT.html
  - https://docs.confluent.io/kafka/design/delivery-semantics.html
  - https://kafka.apache.org/43/design/design/
checked: 2026-12-27
---


## 是什么

消息队列是夹在“发活的人”（producer，生产者）和“干活的人”（consumer，消费者）之间的持久化缓冲区。生产者把消息放进去就可以走了，消费者按自己的速度取走处理。

## 为什么需要

用户下单后要发邮件、扣库存、通知仓库、记分析数据。如果下单接口里依次同步调用四个服务：

- 延迟是四者之和；
- 邮件服务挂了，下单也失败；
- 大促时每秒 5000 单，最慢的服务每秒只能处理 800，直接被压垮。

## 最简单的办法

在进程内开个后台线程，或用内存里的列表当队列。

## 它哪里不够

进程重启，队列里的活全丢。活只能在同一台机器干，加机器没法分担。处理失败了没有记录，也没法重试。

## 怎么工作

换成独立的队列服务，消息写盘并复制。核心问题变成：**消费者取走消息后，队列什么时候可以删掉它？**

### 取走即删：最多一次

消费者拿到消息还没处理完就崩了，消息没了。这叫 at-most-once（最多一次）。

### 处理完才确认：至少一次

队列给出消息后只是暂时**藏起来**一段时间（visibility timeout，可见性超时）。消费者处理完发确认（ack 或删除）；超时没确认，消息重新出现给别人。

```mermaid
sequenceDiagram
  participant P as 生产者
  participant Q as 队列
  participant C as 消费者
  P->>Q: 发送
  Q-->>C: 投递，隐藏 30s
  C->>C: 处理
  C--xQ: 确认丢失
  Q-->>C: 超时后再投递
```

现在不丢了，但会重复：处理完、确认前崩溃，或处理时间超过隐藏时间。这叫 at-least-once（至少一次）。队列分不清“没做”和“做了没说”，正是[部分失败](partial-failure.md)。所以消费者必须[幂等](idempotency.md)。

### 完整的模拟

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE done(msg_id TEXT PRIMARY KEY);
CREATE TABLE stock(n INT); INSERT INTO stock VALUES(10);
""")
queue = [{"id": "m1", "tries": 0}, {"id": "m2", "tries": 0}, {"id": "bad", "tries": 0}]
dead, deliveries = [], 0

while queue:
    msg = queue.pop(0)
    msg["tries"] += 1
    deliveries += 1
    try:
        if msg["id"] == "bad":
            raise ValueError("格式错误")
        with db:                                        # 去重记录和业务同一事务
            db.execute("INSERT INTO done VALUES(?)", (msg["id"],))
            db.execute("UPDATE stock SET n = n - 1")
        if msg["id"] == "m1" and msg["tries"] == 1:
            queue.append(msg)                           # 确认丢了，会重投
    except sqlite3.IntegrityError:
        pass                                            # 处理过了，直接确认
    except ValueError:
        (dead if msg["tries"] >= 3 else queue).append(msg)

print("投递次数:", deliveries)
print("库存:", db.execute("SELECT n FROM stock").fetchone()[0])
print("死信:", [m["id"] for m in dead])
```

实测输出：

```text
投递次数: 6
库存: 8
死信: ['bad']
```

`m1` 投了两次只扣一次库存。

### 毒消息与死信队列

`bad` 这种永远处理不成功的消息会一直重投、占住消费者。超过次数上限就移到 **dead-letter queue**（DLQ，死信队列），告警后人工处理。死信队列没人看，等于丢消息。

### 生产者这一侧也会重复

生产者发消息后超时，同样不知道队列收没收到，只能重发，于是队列里可能有两条内容相同、编号不同的消息。所以去重要用**业务 ID**（订单号、幂等键），不要只靠队列分配的消息 ID。反过来，“改完数据库再发消息”中间崩溃会漏发，解决办法见 [Outbox 与 Saga](saga-outbox.md)。

### 重试要退避

失败的消息如果立刻重新可见，下游故障的几分钟里会被反复处理上千次，很快耗光次数进了死信。应按失败次数把下次可见时间拉长（[退避](retries-backoff.md)），并区分瞬时错误和永远不会成功的错误，后者直接进死信。

### 两种形态

| | 任务队列（如 SQS） | 分区日志（如 Kafka） |
|---|---|---|
| 消费后 | 删除 | 保留一段时间 |
| 进度 | 每条单独确认 | 消费者记录 offset（读到第几条） |
| 多个下游 | 各自一个队列 | 各自一个消费组读同一份 |
| 重放历史 | 一般不行 | 回拨 offset |
| 顺序 | 标准队列不保证 | 单个分区内有序 |

用分区日志时，把同一订单的消息用订单号作分区键，保证它们有序；并行度上限是分区数。offset 是一条水位线，中间某条卡住会挡住同分区后面的。

### 顺序很脆弱

即使队列有序，多个消费者并行、失败重投都会打乱。更稳的做法是让处理不怕乱序：消息带版本号，旧版本直接忽略。

### 积压

生产持续快于消费时，队列只是把过载推迟了。盯两个指标：队列深度和**最老消息的年龄**。积压上升时先看消费者是在报错（重试空转）、变慢（下游问题）还是单纯不够，再决定扩容，并受下游容量限制，见[限流与背压](rate-limiting.md)。

## 取舍

| 得到 | 付出 |
|---|---|
| 解耦、削峰、失败可重试 | 结果变成异步，用户要看“处理中” |
| 消费者可独立扩缩 | 重复和乱序要自己处理 |
| 故障隔离 | 多一个要运维和监控的系统；排查要靠跨服务追踪 |

需要立刻知道结果的（查余额、登录）直接同步调用。

## 工业应用

- **Amazon SQS**：[默认可见性超时 30 秒](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/AboutVT.html)，可对单条消息延长，从首次接收起最长 12 小时；标准队列不保证不重复；可配置死信队列。
- **Apache Kafka**：[默认至少一次](https://docs.confluent.io/kafka/design/delivery-semantics.html)；幂等生产者和事务能在 Kafka 内部做到恰好一次，写到外部系统时仍需另行协调。
- **Agent 后台任务**：长任务放队列、worker 领取并续期，是同一结构，见[状态持久化与可靠执行](durable-execution.md)。

## 理解检查

1. 处理一条消息要 2 分钟，可见性超时 30 秒。会发生什么？
   答：30 秒后被别的消费者拿到，重复并行处理。应延长超时或处理中定期续期，仍要幂等。
2. 先确认再处理有什么后果？什么场景可以接受？
   答：崩溃会丢消息；丢了也无所谓的数据（采样指标）可以。
3. 队列深度持续上涨，直接把消费者加到 10 倍一定好吗？
   答：不一定。瓶颈在下游数据库时会把它压垮；分区日志的并行度还受分区数限制。
4. 换场景：“账户创建”和“账户删除”两条消息乱序到达，怎么办？
   答：消息带递增版本或序号，删除后保留墓碑记录，旧版本的创建被忽略。
5. （先读下面“深入”一节）3 副本、`acks=all`、`min.insync.replicas=2`，挂两台会怎样？
   答：ISR 只剩 1，低于下限，`acks=all` 的写被拒绝。幸存那台如果挂之前就在 ISR 里，它有全部已提交数据；如果它早已落后、被移出 ISR，让它当 leader（unclean election）会丢数据。

## 练习

用 SQLite 实现一个带 `visible_at` 和 `tries` 列的队列：`send`、`receive`、`ack`，时间用参数传入。完成标准：测试覆盖超时重投、超过次数进死信、两个消费者不会同时领到同一条（用条件更新抢占）。

## 深入：分区日志的存储、确认与事务

以 Kafka 为例，前面说的“分区日志”内部是这样的。

### 日志怎么存

每个分区是一个只追加的日志，切成多个**段文件（segment）**。写入是顺序追加；过期数据按整段删除，不用逐条删。另一种保留方式是**日志压缩（compaction）**：至少保留每个 key 的最新值，删除用墓碑（值为空的记录）表示，适合“当前状态”类数据。写入先进操作系统的页缓存，不要求每条立即 [fsync](fsync-durability.md)，耐久性主要靠多机[复制](replication.md)。

### 确认级别

每个分区有一个 leader 和若干副本。跟得上 leader 的那组叫 **ISR**（in-sync replicas，同步副本集合）。一条消息被 ISR 中所有副本写入日志后才算已提交，消费者只读已提交的。

| 生产者 `acks` | 何时算成功 | 什么时候会丢 |
|---|---|---|
| `0` | 发出就算 | 网络或 broker 出错都不知道 |
| `1` | leader 写入 | leader 在副本复制前宕机 |
| `all` | 当前 ISR 全部写入 | ISR 中所有副本都失效 |

`acks=all` 单独并不够：ISR 可能缩到只剩 leader 一个。要配合 `min.insync.replicas`（例如 3 副本设 2），ISR 不足时拒绝写入，这是用可用性换安全。另外若开启 unclean leader election（允许落后的副本当选），已提交的消息可能丢失。

### 幂等生产者与事务

发送超时后重发会写两条。**幂等生产者**给每个生产者分配 ID、给消息编序号，broker 按（生产者, 分区, 序号）丢掉重复。它只覆盖生产者自己的自动重试；应用重启后自己再发一遍，是另一个生产者会话，不会被认出。

**事务**让写多个分区和提交消费位移要么全部生效、要么全部不生效。消费者设 `isolation.level=read_committed` 才会跳过被中止事务的消息。这样“读 Kafka、处理、写回 Kafka”可以做到恰好一次；写数据库、发邮件不在事务里，仍要靠幂等或让对方参与。

```python
log, last_seq = [], {}

def append(pid, seq, value):               # 教学模型：单分区的去重
    if seq <= last_seq.get(pid, -1):
        return "重复，忽略"
    if seq != last_seq.get(pid, -1) + 1:
        return "序号跳跃，拒绝"
    last_seq[pid] = seq
    log.append(value)
    return "写入"

print(append("p1", 0, "a"), append("p1", 0, "a"), append("p1", 2, "c"), append("p1", 1, "b"))
print(append("p2", 0, "a"), log)
```

输出：

```text
写入 重复，忽略 序号跳跃，拒绝 写入
写入 ['a', 'b', 'a']
```

换了生产者身份的 `p2` 又写了一次 `a`，所以业务 ID 去重仍然需要。细节见 [Kafka 设计文档](https://kafka.apache.org/43/design/design/)。在这些日志上做持续计算见[流处理](stream-processing.md)。
