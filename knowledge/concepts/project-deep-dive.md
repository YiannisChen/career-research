---
slug: project-deep-dive
title: Project Deep Dive
zh: 项目深挖
kind: guide
short: 面试官沿着你的项目不断问为什么和如果，检验你是否真的做过决定、理解代价
importance: core
difficulty: 3
depth: L3
depth_why: 能分层讲一个项目，对关键决定给出备选、证据和局限，经得住长时间追问
prerequisites: [design-docs]
related: [behavioral-interview, resume-writing, benchmarking, system-design-interview]
capabilities: [CAP-06, CAP-03]
refs: []
sources:
  - https://www.techinterviewhandbook.org/behavioral-interview/
checked: 2026-12-27
---

## 第三个“为什么”

> “I built a task processing service with FastAPI, PostgreSQL and Redis.”
> “Why Redis?”
> “For the queue.”
> “Why not use a table in PostgreSQL?”
> “Redis is faster.”
> “Did you measure? What happens if Redis restarts?”

到这里常常就停了。项目深挖不是听功能列表，而是顺着一个决定往下问，看它是**你想过的**，还是照着教程抄来的。能撑住追问靠的不是口才，是项目里确实留下了决定和证据。

## 分层讲述

先给短版本，让对方挑感兴趣的地方深入。

| 层 | 时长 | 内容（例子为虚构） |
|---|---|---|
| 一句话 | 10 秒 | “A refund service that stays correct when the payment API times out.” |
| 概览 | 1–2 分钟 | 谁用、问题为什么难、整体结构、你负责的部分、最有说服力的一个结果 |
| 深挖 | 对方主导 | 某个机制、某次故障、某个取舍 |

关键在第一句讲**难点**，不讲技术清单。“stays correct when ... times out” 邀请对方问一个你准备过的问题。

## 画一张能讲的图

```mermaid
flowchart TB
  C["客户端"] --> A["API"]
  A --> D[("任务表")]
  W["worker"] --> D
  W --> P["支付接口"]
```

面试时能在一分钟内画出来，并指着一条请求从进到出走一遍。指出哪一步之后崩溃最麻烦（这里是调了支付接口、还没记录结果）。

## 追问清单

对每个重要组件，事先回答五类问题：

1. **为什么需要？** 去掉它会怎样。
2. **别的选择是什么？** 各自好在哪，什么条件下你会改选。
3. **怎么坏？** 超时、崩溃、重复请求、并发写、依赖不可用。
4. **怎么知道它是对的、够快的？** 测试、指标、测量方法和分母。
5. **量大十倍会怎样？** 第一个瓶颈是什么。

对应上面的例子：第 3 类会问到[幂等性](idempotency.md)、[租约与 fencing token](leader-lease-fencing.md)；第 4 类见[测量性能与写实验报告](benchmarking.md)。如果写[设计文档](design-docs.md)时认真写过备选方案，第 2 类基本现成。

## 弱回答和强回答

同一个问题 “What happens if the worker crashes after calling the payment API?”（项目为虚构）：

弱回答：“We have retry, so it will run again.” 这恰好暴露了重复退款的风险，下一问就接不住。

强回答：

> “The task stays in SENDING. When its lease expires, another worker picks it up. It can't know whether the refund happened, so it first queries the payment provider using the same request id. If the provider has it, we just record DONE. If not, we send again with that id. This relies on the provider supporting lookup by request id; without that, I'd stop and ask a human.”

强回答有四个特征：**沿时间顺序走**、说出**不确定的地方**、给出处理办法、主动讲清**依赖的前提**。最后一点尤其有用：你自己划出边界，比被对方问倒要好。

接下来可能是 “What if the first worker was just slow, not dead?” 这问的是两个 worker 同时认为自己拥有任务，需要用递增的版本号（fencing token）让旧 worker 的写入被拒绝。好项目的追问是一环扣一环的，自己练习时也要这样往下推，直到走到“我没处理”为止。

## 每个决定一张卡片

```markdown
决定：任务队列用数据库表
备选：Redis 列表；托管消息队列
理由：任务状态要和业务数据在同一事务里更新
代价：吞吐受数据库限制
证据：崩溃测试 50 次，重复退款 0 次（虚构数字）
重新考虑的条件：任务量增长到数据库写入成为瓶颈
```

五六张卡片，通常覆盖大部分追问。

## 诚实地划边界

- **团队项目**：先说团队做了什么，再明确 “my part was ...”。别人的部分只讲接口。
- **没做的事**：直接说 “I didn't handle that. If I had to, I would ...”，并讲出思路。
- **用了 AI**：说明生成了哪些部分、你怎么核验、抓到过什么错。讲不清的代码不要作为卖点。
- **规模很小**：不要虚构流量。可以说压测到什么程度，超过后预计哪里先出问题。
- **不知道**：给推理和验证办法，不要编。

## 准备一个“出错的故事”

几乎总会问最难的 bug。好的叙述是一段推理：看到什么现象、先怀疑什么、怎么排除、根因、修复、加了什么防止复发。比“查了很久后解决了”有力得多。排查方法见[调试方法](python-debugging.md)。这个故事也能用于 [Behavioral 面试](behavioral-interview.md)。仓库里当前的主项目设想和每部分能回答的问题见[项目路线](../../docs/04-project-roadmap.md)。

## 理解检查

1. 为什么开场先讲难点，而不是技术栈？
   答：技术栈无法说明你解决了什么；难点让对方知道价值，也把追问引向你有准备的地方。
2. 被问到一个完全没考虑过的故障场景，怎么办？
   答：承认没处理，当场沿请求路径推演后果，提出办法和代价。
3. 换场景：一个 RAG（检索增强生成）问答项目，第 4 类问题会问什么？
   答：评测集怎么来的、怎样区分检索错和生成错、指标分母、改动前后如何对比。见[评测与回归](llm-evaluation.md)。

## 练习

选一个做过的项目，画图、写五张决定卡片，请人连续问二十分钟“为什么”和“如果”。完成标准：记下答不上来的问题，回代码里找到证据或补一个测试，再讲一遍。
