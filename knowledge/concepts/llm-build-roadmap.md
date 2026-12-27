---
slug: llm-build-roadmap
title: Building an LLM Roadmap
zh: 从零实现 LLM：三条线别混在一起
kind: guide
short: 分清模型原理、模型训练、AI 应用工程，并把本路径对到一本从零实现 LLM 的书
importance: useful
difficulty: 1
depth: L1
depth_why: 遇到一个问题能说出它属于哪一层、该去读哪一页
prerequisites: [attention-transformer]
related: [bpe-tokenizer, implement-gpt, training-loop, rag, llm-evaluation]
capabilities: [CAP-04]
refs: []
sources:
  - https://github.com/rasbt/LLMs-from-scratch
checked: 2026-12-27
---

## 同一个抱怨，三种工作

假设（虚构的例子）：你做的客服助手把“退货期限 15 天”答成了“30 天”。有人说换个更大的模型，有人说微调一下，有人说检索没做好。三个人在说三层不同的事。

| 层 | 问的问题 | 手上改的东西 | 怎么算做对 |
|---|---|---|---|
| **模型原理** | 一串 token 怎样变成下一个 token 的概率 | 结构：分词、attention、层 | 形状、因果性、参数量对得上 |
| **模型训练** | 这些参数怎样得到、怎样改 | 数据、损失、优化器、微调方法 | 验证集上的损失和任务指标 |
| **AI 应用工程** | 用现成模型怎样做出可靠功能 | 提示、检索、工具、评测、部署 | 业务用例通过率、延迟、成本 |

上面那个错误，多数情况先查应用层：当前政策有没有放进输入（[RAG](rag.md)），有没有回归用例（[LLM 评测](llm-evaluation.md)）。事实没给到模型，改结构没有用。

```mermaid
flowchart TB
  Q["功能答错了"] --> A{"正确资料在输入里?"}
  A -->|否| R["应用层: 查检索和拼提示"]
  A -->|是| B{"改提示能稳定答对?"}
  B -->|能| P["应用层: 改提示并加回归用例"]
  B -->|不能| T["换模型, 或考虑微调"]
```

这是排查顺序的经验画法，不是定律。

## 这条路径和书怎样对应

参照书是 *Build a Large Language Model (From Scratch)*，配套代码在 [rasbt/LLMs-from-scratch](https://github.com/rasbt/LLMs-from-scratch)，用 PyTorch 一步步写一个类 GPT 模型。下表按该仓库 README 的章节目录对照；本站页面是独立写的讲解和玩具实现，不复述书的内容。

| 书的章节 | 主题 | 本站页面 |
|---|---|---|
| 第 1 章 | 认识大语言模型 | [Token 与分词](tokens-tokenization.md)、[Attention 与 Transformer](attention-transformer.md) |
| 第 2 章 | 处理文本数据 | [手写 BPE](bpe-tokenizer.md)、[Embedding](embeddings.md) |
| 第 3 章 | 实现 attention | [手写 Attention](implement-attention.md) |
| 第 4 章 | 从零实现 GPT | [手写 GPT](implement-gpt.md) |
| 第 5 章 | 在无标注数据上预训练 | [训练循环](training-loop.md)、[采样与解码](sampling-decoding.md) |
| 第 6 章 | 微调做文本分类 | [微调与 LoRA](finetuning-lora.md) |
| 第 7 章 | 微调使模型按指令做事 | [预训练与后训练](pretraining-posttraining.md) |
| 附录 A | PyTorch 入门 | 本站不重复，直接看书的代码 |
| 附录 D | 改进训练循环 | [训练循环](training-loop.md) |
| 附录 E | 用 LoRA 做参数高效微调 | [微调与 LoRA](finetuning-lora.md) |

应用工程这一层（检索、评测、[推理服务](inference-serving.md)、[agent loop](agent-loop.md)）不是这本书主线章节的内容，在本站其他页面。

## 三种代码别混淆

| | 本站玩具代码 | 书的代码 | 生产系统 |
|---|---|---|---|
| 用什么 | 纯 Python 列表、标量自动求导 | PyTorch 张量 | 专门的训练和推理框架、多卡集群 |
| 规模 | 几个到几千个参数 | 能在普通笔记本上跑的小模型 | 参数和数据大许多个数量级 |
| 目的 | 每个数字都看得见 | 学会完整流程 | 吞吐、稳定、成本 |

玩具代码跑通只说明机制理解对了，不说明知道怎样训练一个有用的模型。

## 怎么用这条路径

1. 先确认你在哪一层有问题。只做应用，读到[手写 Attention](implement-attention.md)的机制部分就够用。
2. 想走实现线：每页先自己写，再对照页面代码，最后对照书的 PyTorch 版本。
3. 每一步留一个可运行的测试。下一步出错时，才知道问题不在上一步。

## 理解检查

1. 模型不知道上周发布的产品型号，属于哪一层先处理？
   答：应用层。用检索或直接把资料放进输入；改模型结构和从头训练都不对症。
2. “attention 为什么要 causal mask”属于哪一层？
   答：模型原理。
3. 换场景：分类任务的提示词怎么调都在少数类上出错，手里有几千条标注数据。下一步做什么？
   答：先建固定评测集量出基线，再考虑微调（训练层）；没有基线就无法判断微调有没有用。

## 练习

挑一个你用过的 LLM 功能（或虚构一个），写下三个它可能出错的现象，每个标明属于哪一层、第一步查什么。完成标准：三层各至少一个，且每个“第一步”是能实际执行并观察结果的动作。
