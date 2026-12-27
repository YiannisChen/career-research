---
slug: failover
title: Failover
zh: 故障切换
kind: lesson
short: 主库失效后把一个副本提升为主库；难点是判断它是否真的死了，以及防止两个主库
importance: useful
difficulty: 3
depth: L2
depth_why: 能拆出一次切换的各个步骤和耗时，说明脑裂和数据丢失从哪来，应用侧该怎么配合
prerequisites: [replication, leader-lease-fencing]
related: [partial-failure, retries-backoff, timeouts-connection-pool]
capabilities: [CAP-12, CAP-05]
refs: []
sources:
  - https://www.postgresql.org/docs/16/warm-standby-failover.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts-failover.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Concepts.AuroraHighAvailability.html
  - https://github.com/patroni/patroni
checked: 2026-12-27
---

## 是什么

主库不能服务时，让一个[副本](replication.md)接替它，并让客户端改连新主库。

## 为什么需要

凌晨主库所在机器掉电。副本上数据几乎齐全，但它只读，应用连的也不是它。等人起床处理要 40 分钟。

两个常用指标：**RTO**（Recovery Time Objective，多久恢复服务）和 **RPO**（Recovery Point Objective，最多丢多久的数据）。

## 最简单的办法

监控脚本每秒 ping 主库；ping 不通就提升副本，改应用配置。

## 它哪里不够

ping 不通有很多原因：主库死了；主库正在长时间停顿；监控到主库的网络断了，但应用到主库是好的。监控分不清“死了”和“慢了”，这正是[部分失败](partial-failure.md)。

如果主库其实活着，提升副本后就有**两个主库**同时接受写入（脑裂，split brain），数据分叉，很难合并。

## 怎么工作

```mermaid
flowchart TB
  D["检测：连续多次失败"] --> Q["确认：由多数节点或外部仲裁决定"]
  Q --> F["隔离旧主：吊销租约、关机或让存储拒绝它"]
  F --> P["挑日志最新的副本提升"]
  P --> R["切换访问入口，客户端重连"]
```

每一步都对应一个坑：

- **检测**：超时设短了误切，设长了停机久。
- **隔离旧主**：必须让旧主写不进去，而不只是“认为它死了”。[租约与 fencing token](leader-lease-fencing.md) 讲原理。PostgreSQL 文档把强制关掉旧主称为 [STONITH](https://www.postgresql.org/docs/16/warm-standby-failover.html)（Shoot The Other Node In The Head），并说明数据库本身不提供识别故障和通知副本的系统软件。
- **挑谁**：选重放位置最靠前的。异步复制下仍可能少最后一段，这就是 RPO 大于 0。
- **入口**：常用稳定的域名指向当前主库。客户端缓存旧地址和旧连接，会让恢复时间变长。

PostgreSQL 生态里常见的现成方案是 [Patroni](https://github.com/patroni/patroni)，用 etcd、ZooKeeper 等存放“谁是主”，适合读源码。

### 切换时间花在哪

用一个示例账本算：检测需要连续 3 次、每次间隔 5 秒的心跳失败，约 15 秒；确认和隔离旧主 5 秒；副本重放完剩余日志 10 秒；切换入口和客户端重连 10 秒。合计约 40 秒。想缩短，要分别对付每一项：缩短心跳会增加误判，减少复制延迟能缩短重放，连接超时决定重连有多快。只优化其中一项常常看不出效果。

还要演练。从没切换过的系统，第一次切换往往才发现备库缺权限配置，或应用写死了旧地址。

## 取舍

| 选择 | 得到 | 付出 |
|---|---|---|
| 自动切换 | 恢复快 | 误判时可能造成不必要中断甚至分叉 |
| 人工确认 | 少误切 | 停机久 |
| 切换前要求副本追平 | 少丢数据 | 追不平时无法恢复服务 |

## 工业应用

AWS 文档给出的典型值（实际取决于负载和恢复量）：

| 部署 | 典型切换时间 |
|---|---|
| RDS Multi-AZ DB instance（一个同步备库） | [60–120 秒](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.Failover.html) |
| RDS Multi-AZ DB cluster（两个可读备库） | [通常 35 秒内](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts-failover.html) |
| Aurora，有 reader | [通常 60 秒内，常常 30 秒内](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Concepts.AuroraHighAvailability.html) |

Aurora 按你给 replica 设的优先级挑接班者。

应用侧要做的：连接断开后重连并重新解析域名；重试带[退避](retries-backoff.md)；切换瞬间“COMMIT 有没有成功”可能未知，写操作要[幂等](idempotency.md)。连接池里的旧连接要能被发现并丢弃，见[连接池与超时](timeouts-connection-pool.md)。

## 理解检查

1. 为什么不能只凭“ping 不通”就提升副本？
   答：主库可能还活着，只是网络或停顿问题，会造成两个主库。
2. 切换花了 40 秒，应用却 5 分钟后才恢复，常见原因是什么？
   答：客户端缓存旧 DNS 解析、连接池握着死连接、没有超时。
3. 定时任务系统的“主调度器”切换时有同样风险吗？
   答：有。旧调度器可能只是卡住，醒来继续派任务。需要租约加 fencing token，让下游拒绝过期者。

## 练习

画出“旧主停顿 20 秒后恢复”的时间线：有 fencing 和没有 fencing 时各写进了哪些数据。能指出 fencing 检查必须由**接受写入的一方**执行，就算完成。
