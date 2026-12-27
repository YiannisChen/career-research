---
slug: cloud-service-models
title: Cloud Service Models
zh: 云服务模型
kind: lesson
short: 租云时，哪些层由云厂商管、哪些层仍由你管的几种分工方式
importance: core
difficulty: 1
depth: L2
depth_why: 拿到一个服务能说清哪些事归厂商、哪些归自己，并据此选型
prerequisites: []
related: [regions-availability-zones, compute-options, cloud-iam, cloud-cost]
capabilities: [CAP-06]
refs: []
sources:
  - https://csrc.nist.gov/pubs/sp/800/145/final
  - https://aws.amazon.com/compliance/shared-responsibility-model/
  - https://docs.aws.amazon.com/aurora-dsql/latest/userguide/what-is-aurora-dsql.html
checked: 2026-12-27
---

## 是什么

云服务模型回答一个问题：从机房的电源到你写的业务代码，中间这么多层，**哪几层归云厂商管，哪几层归你管**。常见的分法是 IaaS、PaaS、SaaS 三档，再加上常被单独提起的 serverless。

## 为什么需要

假设你做了一个记账服务：一个 Web 程序加一个数据库，每天几百个用户。要让它上线，至少有这些事要做：

1. 买机器，放进有电、有网、有空调的地方。
2. 装操作系统，打安全补丁。
3. 装语言运行时和数据库。
4. 数据库做备份，机器坏了能换一台。
5. 写业务代码，决定谁能看到谁的账本。

只有第 5 项是你的产品。前四项每家公司做的几乎一样，做错了却会丢数据。云厂商把它们做成可按需租用的服务，问题就变成“租到哪一层”。

## 最简单的办法

**自己买一台服务器，全部自己做。** 一台机器、一个固定 IP，所有东西装在上面。原型阶段这完全可行，而且没有任何东西是黑盒。

## 它哪里不够

- **容量要提前猜。** 按平时的量买，活动当天扛不住；按峰值买，平时大部分时间空转。
- **故障要自己扛。** 硬盘半夜坏了，是你起来换，换之前服务一直停着。
- **扩张慢。** 加机器要采购、上架，以天或周计。
- **重复劳动。** 补丁、备份、监控这些事不会给产品加任何功能。

云计算的定义里强调的正是这几点的反面：按需自助开通、资源池化、能快速伸缩、按用量计费（美国标准机构 NIST，National Institute of Standards and Technology，在 SP 800-145 里的定义）。

## 怎么工作

厂商把硬件做成一个大资源池，用软件切成一份份租出去，并开放 API（Application Programming Interface，程序调用的接口）让你用代码开通和销毁。你租的层级越高，要操心的越少，能改的也越少。

| 模型 | 全称与意思 | 你拿到什么 | 你仍要管 | 例子 |
|---|---|---|---|---|
| IaaS | Infrastructure as a Service，基础设施即服务 | 虚拟机、磁盘、网络 | 操作系统以上的一切 | Amazon EC2 |
| PaaS | Platform as a Service，平台即服务 | 交代码或容器就能跑的平台、托管数据库 | 代码、配置、数据 | 托管应用平台、Amazon RDS |
| SaaS | Software as a Service，软件即服务 | 做好的软件 | 账号、权限、放进去的数据 | 网页邮箱、在线文档 |

**Serverless** 不是“没有服务器”，而是你看不到也不配置服务器：不选机型、不开固定台数，按实际请求或资源用量计费，闲时可以缩到很小。函数服务（FaaS，Function as a Service）是其中一种，有些数据库也这样提供。怎么在虚拟机、容器、函数之间选，见[虚拟机、容器与 Serverless](compute-options.md)。

### 责任共担：托管不等于不用管

AWS（Amazon Web Services）把安全责任分成两句话：厂商负责 **of the cloud**（云本身：硬件、机房、虚拟化层），客户负责 **in the cloud**（云里你放的东西）。分界线随服务移动：

- 租 EC2 虚拟机：客户系统（guest operating system）的补丁、装的软件、防火墙规则都是你的事。
- 用 S3 对象存储或 DynamoDB：系统和平台由 AWS 运维；但数据分类、加密选项、谁有权限访问，仍是你的事。

所以“桶（bucket，对象存储里的容器）被公开导致泄露”通常是客户的配置问题。权限怎么配见 [IAM 与密钥管理](cloud-iam.md)。

### 把记账服务走一遍

| 方案 | 机器坏了谁换 | 数据库备份 | 你要学的 |
|---|---|---|---|
| 一台虚拟机全装上 | 厂商换硬件，你恢复系统和数据 | 自己写脚本 | Linux 运维 |
| 虚拟机跑代码 + 托管数据库 | 应用机你换，数据库厂商切换 | 服务自带，但要设保留期并演练恢复 | 网络与权限 |
| 函数 + serverless 数据库 | 厂商 | 服务提供，仍要确认配置 | 函数的限制与账单 |

## 取舍

| 往高层走得到 | 付出 |
|---|---|
| 少运维，更快上线 | 能调的东西少（比如改不了内核参数） |
| 弹性和高可用由厂商实现 | 单位用量价格通常更高，账单结构更复杂 |
| 按量付费，闲时便宜 | 有配额和运行时限制 |
| 用厂商的专有能力 | 迁走更难（lock-in，锁定） |

没有“最先进的那一层”。判断方法是问两句：这部分工作是不是我产品的差异？我有没有人能在凌晨处理它坏掉的情况？两个答案都是否，就往高层租。长期高负载、需要特殊硬件或深度调优时，低层常更划算（见[云成本](cloud-cost.md)）。

## 工业应用

- **AWS 的责任共担模型**用 EC2（归为 IaaS）和 S3/DynamoDB（更抽象的服务）对比说明分界线，[见官方页面](https://aws.amazon.com/compliance/shared-responsibility-model/)。
- **Amazon Aurora DSQL** 自称 [serverless 的分布式关系数据库](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/what-is-aurora-dsql.html)，用户不做实例开通和打补丁。它的架构见 [Aurora DSQL 架构](aurora-dsql-architecture.md)。
- 跨领域看同一条分界线：调用大模型 API 是租做好的能力；在租来的 GPU（Graphics Processing Unit，图形处理器）虚拟机上自己跑[推理服务](inference-serving.md)则接近 IaaS。我推断选型时的权衡与上表相同。

## 理解检查

1. 你用托管数据库，数据被一条错误的 `DELETE` 删掉了。厂商的高可用能救你吗？
   答：一般不能。复制会把删除同样复制过去。要靠备份或时间点恢复，而保留期设多长、有没有演练过是你的事。
2. 同一个漏洞：操作系统的内核补丁没打。在 EC2 和函数服务上分别归谁？
   答：EC2 上客户系统归客户；函数服务上操作系统由厂商运维，客户仍要负责自己打包的依赖和代码。
3. Serverless 为什么不等于“一定便宜”？
   答：按用量计费在低而不均匀的流量下省钱；流量长期很高且平稳时，固定容量的单价往往更低。
4. 迁移场景：一个团队要给内部工具加登录和文档检索，只有一个人维护。你会怎样选层级？
   答：差异在业务内容上，运维人手少，尽量用现成 SaaS 或高层托管服务；自己只写连接和权限规则。

## 练习

选一个你熟悉的小应用（或虚构的记账服务），画一张表：行是“硬件、操作系统、运行时、数据库、备份、权限、业务代码”，列是 IaaS、PaaS、serverless 三种方案，每格写“厂商”或“我”。**做完的标准**：每个标“我”的格子都能说出一件具体要做的事；至少有一格你发现“托管了但仍要我决定”（例如备份保留期）。
