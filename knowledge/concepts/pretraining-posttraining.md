---
slug: pretraining-posttraining
title: Pretraining and Post-training
zh: 预训练与后训练
kind: lesson
short: 先用海量文本学会续写，再用示范和偏好数据调成会按指令做事的助手
importance: background
difficulty: 2
depth: L1
depth_why: 知道两个阶段各给了模型什么，能判断一个问题该靠提示词、检索还是微调
prerequisites: [attention-transformer]
related: [rag, structured-output, llm-evaluation]
capabilities: [CAP-07]
refs: []
sources:
  - https://arxiv.org/abs/2005.14165
  - https://arxiv.org/abs/2203.02155
  - https://arxiv.org/abs/2305.18290
  - https://platform.claude.com/docs/en/resources/glossary
checked: 2026-12-27
---

## 是什么

**预训练**（pretraining）：在大量无标注文本上训练模型预测下一个 token。**后训练**（post-training）：在此基础上继续训练，让它按人想要的方式回答。

## 为什么需要

向一个只做过预训练的模型输入“帮我写一封请假邮件”，它可能接着写出更多类似的请求，因为网页上这句话后面常常是别人的提问。它会续写，但不知道你要它**照做**。

## 最简单的办法

只做预训练，靠提示词引导：给几个“问题 → 答案”的例子，让它照着格式续写。[GPT-3 论文](https://arxiv.org/abs/2005.14165)（1,750 亿参数）展示了这种 few-shot（少量示例）能力：不更新参数，只靠输入里的示例就能做新任务。

## 它哪里不够

续写目标忠实于训练语料的分布，语料里有错的、无礼的、答非所问的内容。示例写法稍变，行为就变。Claude 文档也说预训练模型[本身并不擅长回答问题或遵循指令](https://platform.claude.com/docs/en/resources/glossary)。

## 怎么工作

```mermaid
flowchart TB
  P["预训练: 预测下一个 token"] --> S["监督微调: 学示范回答"]
  S --> R["偏好优化: 学哪个回答更好"]
```

1. **监督微调**（SFT，Supervised Fine-Tuning）：人写好“指令 → 理想回答”，照着训练。局限是只教了“这样答”，没教“那样不好”。
2. **偏好优化**：让人给同一问题的几个回答排序。RLHF（Reinforcement Learning from Human Feedback，基于人类反馈的强化学习）先训一个打分模型，再用强化学习让回答得高分。[InstructGPT 论文](https://arxiv.org/abs/2203.02155)报告：人工评估中，13 亿参数的 InstructGPT 输出比 1,750 亿参数的 GPT-3 更受偏好。[DPO](https://arxiv.org/abs/2305.18290)（Direct Preference Optimization）省掉单独的打分模型和强化学习，直接用偏好对做训练。

后训练还能教会调用工具、按格式输出等行为，各厂商的具体配方多数没有公开。

## 取舍

对应用开发者，实际问题是“缺的是什么”：

| 缺什么 | 先试什么 |
|---|---|
| 模型不知道公司内部或最新的事实 | [检索（RAG）](rag.md) |
| 格式或风格不稳 | 提示词和[结构化输出](structured-output.md) |
| 提示词试尽仍不稳，且有大量标注样本 | 微调 |

微调需要数据、[评测](llm-evaluation.md)和长期维护，换基座模型时常要重做。

## 工业应用

上面三篇论文是公开的一手描述。想看最小实现，可读 [LLMs from scratch](https://github.com/rasbt/LLMs-from-scratch)，它包含预训练和微调的代码。

## 理解检查

1. 预训练和后训练各解决什么？
   答：预训练让模型掌握语言和大量知识，后训练让它按指令和偏好来回答。
2. RLHF 为什么需要人给回答排序，而不只写标准答案？
   答：很多任务没有唯一答案，比较好坏比写出最优答案容易，也能表达“这种回答不好”。
3. 换场景：客服机器人答不出上周改的退货政策，该微调吗？
   答：不该。事实更新快，用检索把当前政策放进输入更合适，改起来也便宜。
