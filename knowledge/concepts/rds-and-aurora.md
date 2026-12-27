---
slug: rds-and-aurora
title: Amazon RDS and Aurora
zh: Amazon RDS 与 Aurora
kind: lesson
short: RDS 托管常见数据库引擎；Aurora 保留 MySQL/PostgreSQL 接口，但把存储换成跨三个可用区的共享存储卷
importance: useful
difficulty: 2
depth: L2
depth_why: 能对比单实例、Multi-AZ、读副本和 Aurora 各防什么故障、能不能扩读
prerequisites: [replication]
related: [failover, aurora-storage, regions-availability-zones]
capabilities: [CAP-11, CAP-12]
refs: []
sources:
  - https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZSingleStandby.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.StorageReliability.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Replication.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-global-database.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.html
  - https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Concepts.AuroraHighAvailability.html
checked: 2026-12-27
---

## 是什么

**Amazon RDS**（Relational Database Service）是 AWS 的托管关系数据库服务，引擎有 MySQL、PostgreSQL、MariaDB、Oracle、SQL Server、Db2。**Amazon Aurora** 归在 RDS 名下，提供 MySQL 兼容和 PostgreSQL 兼容两个版本，存储层是 AWS 自己做的。

## 为什么需要

三人团队在一台云虚拟机上自己装 PostgreSQL。打补丁、备份、演练恢复、凌晨切换，全要自己做。备份脚本两个月前就静默失败了，没人发现。

## 最简单的办法

虚拟机加自己写脚本。完全可控。

## 它哪里不够

这些运维工作和业务无关，做错的代价很高。托管服务接手[备份、打补丁、故障检测和恢复](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html)。表结构、索引、慢查询仍然是你的事。

## 怎么工作

按“要防什么”一层层加：

| 部署方式 | 防什么 | 能否扩读 |
|---|---|---|
| 单实例 | 有备份可恢复，故障时中断 | 否 |
| Multi-AZ DB instance | 实例或[可用区](regions-availability-zones.md)故障；[同步备库](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZSingleStandby.html) | 否，备库不接读 |
| Multi-AZ DB cluster | 同上；[一个 writer 两个可读 reader，半同步](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/multi-az-db-clusters-concepts.html) | 是 |
| 读副本 | 主要扩读；[异步](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html)，可手动提升 | 是 |

这些方式的底层仍是引擎自己的[复制](replication.md)：每台机器一份完整数据。加一个副本要拷一遍数据，副本靠重放追赶。

### Aurora 换了什么

Aurora 把数据放进一个**集群卷**（cluster volume）：[跨三个可用区保存副本，份数与实例数量无关](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.StorageReliability.html)。计算实例只是连到这个卷上。

```mermaid
flowchart TB
  W["writer 实例"] --> V["集群卷：三个可用区"]
  R1["reader 实例"] --> V
  R2["reader 实例"] --> V
```

由此得到：

- 加 reader 不用拷贝数据，最多 [15 个](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Replication.html)，延迟通常远小于 100 毫秒。
- [writer 故障时提升一个 reader](failover.md)，数据本来就在共享卷里。
- 仍然**只有一个 writer**（常规 Aurora 集群）。写入扩展要靠更大的实例或另外的方案。

存储内部怎么做见 [Aurora 存储](aurora-storage.md)。

跨 Region 用 **Aurora Global Database**：一个主 Region 可写，[最多 10 个只读次 Region，复制延迟通常低于一秒](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-global-database.html)。负载起伏大可以用 [Aurora Serverless](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.html)，按需以 0.5 ACU（Aurora Capacity Unit）为步长调整容量。

名字里有 Aurora 的 [Aurora DSQL](aurora-dsql-architecture.md) 是另一套架构，不要混为一谈。

### 应用怎么连

Aurora 集群提供不同的[入口地址](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Concepts.AuroraHighAvailability.html)：cluster endpoint 总指向当前 writer，故障切换后地址不变；reader endpoint 把只读连接分到各 reader。应用要把写和允许稍旧的读分开配置两个连接池，读己之写的请求仍走 writer（原因见[复制延迟](replication.md)）。

## 取舍

| 选 | 得到 | 付出 |
|---|---|---|
| 虚拟机自建 | 任意版本和插件 | 全部运维 |
| RDS | 原版引擎，托管 | 不能登录操作系统，插件受限 |
| Aurora | 快速加副本和切换，存储自动增长 | 专有实现；价格结构不同，按负载算 |

## 工业应用

本页本身就是产品对照。Aurora 存储计费有 Standard 和 I/O-Optimized 两种配置，AWS 建议[当 I/O 费用占总花费 25% 以上时考虑后者](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.StorageReliability.html)。

## 理解检查

1. 报表把主库打满，开了 Multi-AZ DB instance，能把报表发到备库吗？
   答：不能，单备库形式不接读。用读副本或 DB cluster。
2. Aurora 只有一个 writer 实例，没有 reader，实例故障时数据会丢吗？服务呢？
   答：数据在三个可用区的卷里，仍在；服务要等新实例建好，会中断较久。所以建议至少一个 reader 在另一个可用区。
3. Aurora 能不能靠加 reader 提高写入吞吐？
   答：不能，写只走 writer。
4. 整个 Region 不可用时，Multi-AZ 有用吗？
   答：没有。Multi-AZ 在一个 Region 内。需要跨 Region 副本或 Global Database，并接受异步带来的少量丢失风险。
