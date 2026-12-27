---
slug: resume-writing
title: Resume Writing
zh: 简历里怎样写项目
kind: guide
short: 每条写清你做了什么、用什么办法解决什么难点、有什么可核对的结果
importance: useful
difficulty: 1
depth: L3
depth_why: 能把一个项目写成三条经得住追问的要点，每个数字说得出来源
prerequisites: [project-deep-dive]
related: [behavioral-interview, benchmarking]
capabilities: [CAP-03]
refs: []
sources:
  - https://www.techinterviewhandbook.org/resume/
checked: 2026-12-27
---

## 读的人只扫几眼

虚构的项目条目：

> - Developed a backend system using Python, FastAPI, PostgreSQL, Redis, Docker.
> - Responsible for API development and database design.
> - Improved system performance and reliability.

读完不知道系统做什么、难在哪、哪部分是你做的、“improved” 是多少。招聘方要在很短时间里从很多简历中决定要不要聊，一条要点必须自己就能说明问题。

## 一条要点的骨架

**动词 + 做了什么 + 怎么做（解决哪个难点）+ 结果或验证。**

改写（内容和数字均为虚构）：

> - Built a refund service that survives worker crashes, using a PostgreSQL state machine and idempotency keys.
> - Killed workers at 3 points in the workflow across 150 test runs; no duplicate refunds observed.
> - Cut p95 lookup latency from 38 ms to 4 ms on 100k rows by adding a composite index; documented the write cost.

逐条看变化：

| 原来 | 现在 |
|---|---|
| Developed a backend system | 说了系统做什么、难点是崩溃 |
| Responsible for | 用动词开头：Built、Killed、Cut |
| Improved reliability | 写了验证方法、分母和观察结果 |
| Improved performance | 前后数值、数据规模、手段 |

注意写的是 “no duplicate refunds observed”（这些测试里没观察到），不是 “guarantees exactly-once”。后者你很难证明。

## 数字从哪里来

只写测过的。可用的量：延迟分位数、吞吐、数据规模、测试或故障注入次数、评测正确率和样本数、用户数。没有可靠数字时，写具体行为：“added a test that fails when a user can read another tenant's data”。编一个百分比会在追问时崩掉。测量方法见[测量性能与写实验报告](benchmarking.md)。

检查每条：能否回答“分母是什么、什么环境、你怎么测的”。

## 改一条要点的过程

用虚构的评测项目演示，每一轮只补一个缺口：

1. “Worked on evaluation.”（做了什么都没说）
2. “Built an evaluation script for a Q&A bot.”（有对象了）
3. “Built a regression eval for a Q&A bot that separates retrieval misses from wrong answers.”（有难点了）
4. “Built a 60-question regression eval for a Q&A bot that separates retrieval misses from wrong answers; it caught a chunking change that broke 7 questions.”（有规模和证据）

第 4 版里的 60 和 7 都必须能在记录里找到。如果只跑过一次、没抓到过问题，就停在第 3 版，它已经比第 1 版好很多。

## 整页的安排

- 实习生和应届通常一页。
- 版式简单、单栏，方便机器解析；现成模板如 [Jake's Resume](https://www.overleaf.com/latex/templates/jakes-resume-anonymous/cstpnrbkhndn)。更多格式建议见 [Tech Interview Handbook 的简历指南](https://www.techinterviewhandbook.org/resume/)。
- 项目挑两到三个能深挖的，相关的放前面；每个给链接，打开后 README 能说明问题和怎么运行。
- 技能栏只写被追问也能应对的。
- 针对岗位调整顺序和措辞，用 JD 里的词描述你**确实做过**的事。
- 学位和毕业时间写学校认可的；工作许可问题如实回答。

## 写完后的自查

把每条要点遮住公司和项目名，问三个问题：换到别人的简历上是否也成立（成立说明太空）？面试官看完最可能追问什么，我有没有准备？和这个岗位的要求有没有关系？过不了的条目，改写或删掉。宁可两个说得清的项目，也不要五个只剩技术名词的项目。再请一个没见过项目的人读一遍，让对方复述系统做什么；复述错了，问题在文字，不在读者。

## 写不实的边界

团队成果要能分出你的部分。提交但未合并的开源改动写 “Submitted a PR ...”，不写 “Contributed to”。只做过概念实验的产品，不写成用过该产品。AI 协助写的代码可以写进项目，前提是你能解释和核验它。

简历上的每一行都是[项目深挖](project-deep-dive.md)的入口：写上去，就等于邀请对方问。

## 理解检查

1. “Improved performance by 40%” 缺什么？
   答：什么指标、在什么数据和环境下、怎么测、用什么办法。
2. 项目没有任何用户和性能数据，还能写出有力的要点吗？
   答：能。写解决的难点和验证方式，例如处理了哪种故障、用什么测试证明。
3. 换场景：把 “Worked on RAG chatbot” 改成一条更好的要点（自己设定虚构细节）。
   答：例如 “Built a document Q&A service with retrieval and citation checks; created a 60-question eval set and used it to catch retrieval regressions.”

## 练习

给一个项目写三条要点，每条旁边注明数字或结论的来源（脚本、日志、测试名）。完成标准：没有来源的数字全部删掉；让别人读一遍后能说出系统做什么、难在哪。
