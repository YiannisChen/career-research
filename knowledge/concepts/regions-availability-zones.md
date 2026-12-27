---
slug: regions-availability-zones
title: Regions and Availability Zones
zh: Region 与 Availability Zone
kind: lesson
short: Region 是彼此隔离的地理区域，AZ 是区域内故障相互独立的机房组
importance: core
difficulty: 2
depth: L2
depth_why: 能说清一个部署在单机、单 AZ、单 Region 故障时分别会发生什么
prerequisites: [cloud-service-models]
related: [replication, failover, quorum, cloud-cost]
capabilities: [CAP-12, CAP-06]
refs: []
sources:
  - https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html
  - https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/availability-zones.html
  - https://docs.aws.amazon.com/ram/latest/userguide/working-with-az-ids.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.StorageReliability.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-global-database.html
  - https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/V2globaltables_HowItWorks.html
checked: 2026-12-27
---


## 是什么

**Region（区域）** 是云厂商在一个地理区域里的一套资源，各 Region 之间设计成相互隔离。**Availability Zone（AZ，可用区）** 是 Region 内部的划分：一个 AZ 是一个或多个数据中心，有自己独立的供电和网络。AWS 的说明是同一 Region 的 AZ 之间有足够距离（最远约 100 公里）以避免一起出事，又近到可以在个位数毫秒内做同步复制。

它们是云上设计的**故障边界**：你决定把东西放进几个边界，就决定了哪种故障能扛过去。

## 为什么需要

一个下单服务，一台虚拟机加一个数据库，放在同一个机房。某天下午机房配电故障，停了两小时。假设平时每分钟 50 单，这两小时就是 6,000 单。代码没有任何 bug，问题只是**所有东西在同一个会一起坏的地方**。

## 最简单的办法

**同一个机房里放两台机器**，前面加[负载均衡](load-balancing.md)。一台硬盘坏了，另一台继续服务。

## 它哪里不够

两台机器共享很多东西：配电、空调、机房的网络出口，可能还有同一个机架。它们不是独立故障的。可以用数字看差别。假设单机可用性 99%（不可用概率 1%），两台**完全独立**时同时坏的概率是 0.01%。但如果机房本身有 0.1% 的时间整体不可用，这 0.1% 会直接吃掉前面的收益：

```python
def down(single, shared):
    # shared: 两台一起坏的公共原因；single: 各自独立坏的概率
    return shared + (1 - shared) * single ** 2

hours = 24 * 365
for name, p in [("一台机器", 0.001 + 0.999 * 0.01),
                ("同机房两台", down(0.01, 0.001)),
                ("两个机房各一台", down(0.001 + 0.999 * 0.01, 0.00001))]:
    print(f"{name}: 不可用 {p:.4%}，约 {p * hours:.1f} 小时/年")
```

输出：

```text
一台机器: 不可用 1.0990%，约 96.3 小时/年
同机房两台: 不可用 0.1100%，约 9.6 小时/年
两个机房各一台: 不可用 0.0131%，约 1.1 小时/年
```

数字全是为演示假设的，不是任何厂商的实测值；而且它忽略了切换本身花的时间和切换失败。结论可靠的部分是：**副本的价值取决于它们会不会一起坏。**

## 怎么工作

按影响范围从小到大排：

| 故障 | 例子 | 能扛住它的部署 |
|---|---|---|
| 单个进程或机器 | 内存溢出、磁盘坏 | 多实例 + 健康检查 |
| 整个 AZ | 供电、制冷、局部水灾 | 实例和数据分布在 ≥2 个 AZ |
| 整个 Region 或 Region 级服务 | 大范围故障、控制面事故 | 第二个 Region 的备份或热备 |

### 跨 AZ：默认的高可用做法

```mermaid
flowchart TB
  LB["负载均衡"] --> A1["AZ-a 应用"]
  LB --> B1["AZ-b 应用"]
  A1 --> P["AZ-a 主库"]
  B1 --> P
  P -->|同步复制| S["AZ-b 备库"]
```

图里 AZ-a 整个挂掉时：负载均衡的健康检查把流量只发给 AZ-b；备库被提升为主库，这叫[故障切换](failover.md)。同步复制意味着提交要等另一个 AZ 确认，多一点写延迟，换来切换时不丢已提交的数据。复制的细节见[复制与读副本](replication.md)。

两个容易漏掉的点：

- **剩下的容量够不够。** 两个 AZ 平分流量时，一个挂掉后另一个要吃下自己原来两倍的量。想不依赖临时扩容，就要平时多开。三个 AZ 时，丢一个只需剩下两个各多承担一半。
- **无状态和有状态要分开想。** 应用实例多开即可；数据库要解决“谁是主、会不会两个都以为自己是主”，这涉及 [Quorum](quorum.md) 和[租约与 fencing](leader-lease-fencing.md)。

### 跨 Region：另一个量级的问题

Region 之间相距远，往返延迟常是几十到上百毫秒（光在光纤里每 1,000 公里往返约 10 毫秒，实际路由更长）。同步写要每次付这个延迟；异步复制快，但故障时最近的写入可能丢。通常用两个指标描述目标：**RPO**（Recovery Point Objective，最多丢多长时间的数据）和 **RTO**（Recovery Time Objective，多久恢复服务）。备份到另一个 Region 便宜但 RTO 长；两个 Region 同时服务最贵，还要处理写冲突。跨 Region 还受数据合规和用户距离影响。

一个实用细节：AWS 里 `us-east-1a` 这种 AZ **名字**在不同账户里可能对应不同的物理位置；要跨账户对齐，用 AZ ID（如 `use1-az1`）。

## 取舍

| 做法 | 得到 | 付出 |
|---|---|---|
| 单 AZ | 便宜、延迟低、简单 | AZ 故障即停机 |
| 多 AZ | 扛机房级故障 | 冗余实例费用、跨 AZ 流量费、切换逻辑 |
| 多 Region | 扛区域级故障、就近访问 | 延迟或数据丢失二选一，运维复杂很多 |

多 Region 不是默认选项。没有演练过的备用 Region，出事时经常切不过去。

## 工业应用

- **Amazon EC2**：[每个 Region 有多个隔离的 AZ](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/using-regions-availability-zones.html)，资源默认不跨 Region 复制。
- **AZ 的设计**：独立供电与网络、部署更新在时间上错开，见 [AWS Fault Isolation Boundaries 白皮书](https://docs.aws.amazon.com/whitepapers/latest/aws-fault-isolation-boundaries/availability-zones.html)。
- **Amazon Aurora**：[集群卷在一个 Region 的三个 AZ 上保存数据副本](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.StorageReliability.html)，见 [Aurora 的存储](aurora-storage.md)。
- **AZ 名字与 ID**：[AZ ID 文档](https://docs.aws.amazon.com/ram/latest/userguide/working-with-az-ids.html)。

## 理解检查

1. 为什么“同一机房两台机器”远达不到两台独立机器的可用性？
   答：供电、网络等公共原因让两台一起坏，公共原因的概率不会因为加机器而相乘变小。
2. 应用部署在两个 AZ，数据库只在 AZ-a。AZ-a 挂掉会怎样？
   答：AZ-b 的应用活着但读写不了数据库，整体仍不可用。可用性由最弱的必经依赖决定。
3. 三个 AZ 均分流量，平时每个实例 CPU 60%。丢一个 AZ 且来不及扩容时会怎样？
   答：剩下两个各承担 1.5 倍，约 90%，还能扛但排队明显；平时超过约 66% 就会过载。
4. 迁移场景：你的 agent 服务把任务状态存在运行它的虚拟机本地磁盘上。多开两个 AZ 就高可用了吗？
   答：没有。状态仍绑在单机上。要把状态放到跨 AZ 复制的存储里，新实例才能接手，见[状态持久化与可靠执行](durable-execution.md)。

## 练习

为一个虚构的预约系统（网页、API、数据库、定时发提醒的任务）画部署图，然后依次划掉“一台应用机”“一个 AZ”“整个 Region”，写出每次划掉后什么还能用、丢多少数据、谁来切换。**做完的标准**：每种故障都有明确的 RPO 和 RTO 目标（可以是“接受停机一天”）；找出了至少一个单点（常见的是定时任务只能有一个在跑）。

## 深入：多区域多活

**多活（active-active）**指多个 Region 同时接收流量。先分清“读多活”和“写多活”，难度差很多。

| 形态 | 写在哪 | 主要代价 |
|---|---|---|
| 主备 | 只有主 Region，备用不接流量 | 切换慢，备用平时闲置 |
| 读多活 | 写回主 Region，各地本地读 | 写延迟高；本地读可能旧 |
| 按用户归属（分单元） | 每个用户固定一个 Region 写 | 跨单元操作、归属迁移复杂 |
| 异步写多活 | 任意 Region 写 | 并发修改冲突；故障时未复制的写可能丢 |
| 同步跨 Region 写 | 提交前等另一个 Region | 每次写付跨区往返；分区时部分请求被拒 |

异步写多活必须回答冲突怎么解决，见[多主冲突与 CRDT](crdt-multi-leader.md)。余额、库存这类约束通常让它们按归属单写。要守住“已确认的写不丢且各处读到最新”，就得同步确认，见 [CAP 与 PACELC](cap-pacelc.md)。两个 Region 在彼此失联时无法安全地互相裁决，常需要第三处的投票者。

切换时还有三件事容易漏：流量怎么导过去（[DNS](dns.md) 缓存使切换不是瞬时的）；旧主恢复后怎样阻止它继续写（[fencing](leader-lease-fencing.md)）；剩下的 Region 容量是否够。

产品例子：[Aurora Global Database](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-global-database.html) 只有主 Region 执行写，次级只读（可选写转发回主），复制通常在 1 秒内，计划内 switchover 无数据丢失，故障 failover 是另一套操作。DynamoDB global tables 则提供[异步的 MREC 和强一致的 MRSC 两种模式](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/V2globaltables_HowItWorks.html)。
