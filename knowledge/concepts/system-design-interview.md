---
slug: system-design-interview
title: System Design Interview
zh: 系统设计面试
kind: guide
short: 在有限时间内把一个模糊需求收窄成几个目标，给出能跑通的结构，再深入一两个难点
importance: useful
difficulty: 3
depth: L2
depth_why: 能按步骤推进一道题，说清数据、接口、主要瓶颈和取舍；不要求资深深度
prerequisites: [system-design-method]
related: [project-deep-dive, caching, sharding-partitioning]
capabilities: [CAP-06, CAP-03]
refs: [RES-GEN-18]
sources:
  - https://www.hellointerview.com/learn/system-design/in-a-hurry/introduction
  - https://github.com/donnemartin/system-design-primer
checked: 2026-12-27
---

## 和做设计有什么不同

题目常常只有一句：“Design a URL shortener.” 实际工作中你有几天和同事；面试里只有几十分钟，而且对方想看你**怎么缩小问题**。设计方法本身见[系统设计方法](system-design-method.md)，这页讲在面试里怎么用。

实习面试是否考这一轮，因公司和团队而异；以 recruiter 给的流程说明为准。

## 常见失败

| 表现 | 问题 |
|---|---|
| 立刻画负载均衡、Kafka、三层缓存 | 还不知道要解决什么 |
| 背一个标准答案 | 对方改一个条件就接不上 |
| 一直问需求，不给结构 | 没有可讨论的东西 |
| 只说组件名 | 说不出数据怎么流、失败怎么办 |

## 一条推进顺序

```mermaid
flowchart TB
  A["功能与规模"] --> B["接口与数据"]
  B --> C["最简单能跑的结构"]
  C --> D["找瓶颈和故障点"]
  D --> E["深入一两处，讲取舍"]
```

## 走一遍短链接（假设为自编）

**1. 范围。** 功能只做两个：长链接换短码；访问短码跳转。不做统计和账号。约束：每天 100 万次创建，读是写的 100 倍。

**2. 估算。** 一天约 86,400 秒，100 万次写约每秒 12 次，读约每秒 1200 次；峰值另乘系数。保存 5 年约 18 亿条，每条按 500 字节，约 900GB。估算的目的是判断“一台数据库够不够”，一位有效数字足够。

**3. 接口和数据。**

```text
POST /links {url} -> {code}
GET  /{code}      -> 302 跳转
links(code 主键, url, created_at)
```

**4. 最简单的结构。** 无状态服务 + 一个数据库。先说明它能工作，再看哪里不够。

**5. 深入。**

- 短码怎么生成？自增 id 转 62 进制：短且不冲突，但可被枚举；随机串：难猜，但要在冲突时重试。7 位 62 进制约有 3.5 万亿种。
- 读多：热门链接放[缓存](caching.md)，代价是删除或修改后有过期窗口。
- 数据增长：单机放不下或写入成瓶颈时再[分片](sharding-partitioning.md)，按 code 哈希。
- 故障：缓存挂了，请求全部打到数据库能否承受？见[限流与背压](rate-limiting.md)。

整个过程每一步都说“我选 X，因为这个约束；如果约束变成 Y，我会改”。

## 应对条件变化

对方常常中途改条件，这不是说你错了。先说新条件打破了哪个假设，再改受影响的部分，其余保持不变。例如“链接要能一小时后过期”：打破的是“数据只增不改”，需要在表里加过期时间、读取时判断、缓存 TTL 不超过剩余寿命、后台清理旧行。没有理由推翻整个设计。

## 时间不多时讲什么

宁可把一个难点讲透，也不要列十个组件。对方给方向（“What if a celebrity's link goes viral?”）时，跟着走，那就是他想评的部分。

初级候选人更应该把基础说扎实：接口、数据模型、索引、一次请求的路径、一种故障。没用过的组件可以说明它解决什么问题，但不要假装熟悉内部实现。

## 进一步

- [System Design in a Hurry](https://www.hellointerview.com/learn/system-design/in-a-hurry/introduction)：面试框架和常见组件，部分内容付费。
- [System Design Primer](https://github.com/donnemartin/system-design-primer)：组件与取舍的开源索引。

做过的项目是最好的练习材料，见[项目深挖](project-deep-dive.md)。

## 理解检查

1. 为什么先给单机方案，而不是直接分布式？
   答：它确认功能和数据流正确，并让每个新增组件都有明确理由。
2. 估算算出每秒 12 次写，说明什么？
   答：写入量很小，单个数据库通常足以承担，不需要为写吞吐分片；要关注的是读和数据总量。
3. 换场景：要求“访问次数实时统计”，什么会变？
   答：每次读都产生写。可异步发事件再批量聚合，代价是计数有延迟，需处理重复事件。

## 练习

用 35 分钟对着录音设计一个“定时提醒服务”。完成标准：有两个以内的核心功能、一个量级估算、接口和表、一张结构图、一个故障场景（例如发送成功但没记录）和取舍。
