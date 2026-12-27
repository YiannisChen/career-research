---
slug: context-window-kv-cache
title: Context Window and KV Cache
zh: 上下文窗口与 KV Cache
kind: lesson
short: 模型一次能看的 token 有上限；缓存算过的 key 和 value 让生成变快，但很占显存
importance: core
difficulty: 2
depth: L2
depth_why: 能解释首字延迟和逐字速度从哪来、前缀缓存为什么能省钱以及怎样会失效，会做显存估算
prerequisites: [attention-transformer]
related: [inference-serving, context-engineering, caching, quantization]
capabilities: [CAP-10]
refs: []
sources:
  - https://arxiv.org/abs/2305.13245
  - https://arxiv.org/abs/2307.03172
  - https://platform.claude.com/docs/en/build-with-claude/prompt-caching
  - https://platform.claude.com/docs/en/resources/glossary
checked: 2026-12-27
---

## 是什么

**上下文窗口**（context window）：模型一次请求里能处理的 token 上限，输入和生成的输出通常都算在内。

**KV cache**：生成时保存每个已处理 token 的 key 和 value（见 [Attention](attention-transformer.md)），下一步直接用，不重算。

模型本身不记得上一次对话。聊天的“记忆”是应用每次把历史重新发过去。

## 为什么需要

一个文档问答产品：每次请求带一份 5 万 token 的手册和一句问题，回答 500 token。用户抱怨两件事：要等好几秒才出第一个字；账单比预期高得多。两件事的根都在“这 5 万 token 每次怎样被处理”。

## 最简单的办法

每生成一个 token，把全部已有内容重新送进模型算一遍。

## 它哪里不够

要生成 500 个 token，就要把 5 万多 token 处理 500 遍，约 2,500 万 token 的工作量。但仔细看 attention：因为有 causal mask，**旧 token 的 key 和 value 只取决于它前面的内容**，后面追加新 token 不会改变它们。那就存下来。

## 怎么工作

### 两个阶段

```mermaid
sequenceDiagram
  participant App as 应用
  participant S as 推理服务
  App->>S: 指令 + 手册 + 问题
  Note over S: prefill: 一次并行处理全部输入
  S-->>App: 第 1 个 token
  Note over S: decode: 每步处理 1 个新 token
  S-->>App: 第 2、3 ... 个 token
```

- **Prefill**：处理全部输入，建立缓存。可以大量并行，计算密集。它决定 **TTFT**（Time To First Token，[首个 token 的延迟](https://platform.claude.com/docs/en/resources/glossary)）。
- **Decode**：一步一个 token。每步计算量小，但要读出整个缓存和模型权重，主要受显存带宽限制。它决定逐字输出的速度。

所以两个抱怨要分开量：首字慢看输入长度和排队；出字慢看批次和硬件。

### 缓存有多大

每个 token 的大小 = 2（key 和 value）× 层数 × KV head 数 × 每个 head 的维度 × 每个数的字节数。下面假设一个模型：32 层、32 个 head、head 维度 128、16 位浮点。

```python
def kv_bytes(tokens, layers=32, kv_heads=32, head_dim=128, bytes_per=2):
    return 2 * layers * kv_heads * head_dim * bytes_per * tokens

print(kv_bytes(1) // 1024, "KiB/token")
for n in (1_000, 50_000, 200_000):
    print(n, f"{kv_bytes(n) / 2**30:.1f} GiB", f"8 个 KV head: {kv_bytes(n, kv_heads=8) / 2**30:.1f} GiB")

recompute = sum(50_000 + i for i in range(500))
print("不缓存要处理", recompute, "token；缓存后", 50_000 + 500 - 1)
```

实测输出：

```text
512 KiB/token
1000 0.5 GiB 8 个 KV head: 0.1 GiB
50000 24.4 GiB 8 个 KV head: 6.1 GiB
200000 97.7 GiB 8 个 KV head: 24.4 GiB
不缓存要处理 25124750 token；缓存后 50499
```

按这个假设，一个 5 万 token 的请求光缓存就占 24 GiB。**能同时服务多少个长请求，常常由显存决定，而不是算力。** 表里的“8 个 KV head”是 [GQA](https://arxiv.org/abs/2305.13245)（Grouped-Query Attention）的做法：几个 query head 共用一组 key/value。也可以对缓存做[量化](quantization.md)。

### 跨请求复用：前缀缓存

同一本手册被问 1,000 次，prefill 不必做 1,000 次。如果新请求的开头和之前某个请求**逐个 token 相同**，那段缓存可以直接用。这叫 prefix caching 或 prompt caching。

它必须是前缀，因为每个 token 的缓存依赖前面的全部内容：开头改一个字，后面全部作废。于是有一条工程规则：

| 放前面（稳定） | 放后面（变化） |
|---|---|
| 工具定义、系统指令、长文档 | 用户问题、时间戳、检索结果 |

常见的坑：在系统提示第一行写当前时间；工具列表顺序每次随机（比如从无序集合生成）。两者都让命中率变成零。

这和一般的[缓存](caching.md)问题同源：键是什么、多久过期、命中率怎么量。

### 长上下文不只是贵

放得下不等于用得好。[Lost in the Middle](https://arxiv.org/abs/2307.03172) 在它测试的模型上发现，相关信息放在长输入的中间时表现明显变差，开头和结尾更好。新模型的程度要自己[评测](llm-evaluation.md)。历史太长时怎样裁剪和压缩，见[上下文管理](context-engineering.md)。

## 取舍

| 做法 | 得到 | 付出 |
|---|---|---|
| KV cache | 不重算旧 token | 显存随长度线性增长 |
| 前缀缓存 | 降低首字延迟和输入费用 | 提示结构受限；缓存会过期；写入可能加价 |
| 塞全部文档 | 实现简单 | 每次都付长输入的代价 |
| [检索](rag.md)后只放相关段落 | 输入短 | 可能漏掉需要的段落 |

## 工业应用

- **Claude prompt caching**：按 [tools、system、messages 的顺序构成前缀](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)，要求缓存段 100% 一致；默认有效期 5 分钟，使用时刷新，另有 1 小时选项；5 分钟缓存的写入价是基础输入价的 1.25 倍，读取价远低于基础价（多数模型 0.1 倍，部分模型更低）。价格和模型列表会变，以当前文档为准。
- **自建推理**：服务框架怎样管理这些缓存，见[推理服务与 Batching](inference-serving.md)。

## 理解检查

1. 为什么 KV cache 可以安全复用旧 token 的结果？
   答：causal mask 下，一个位置的 key/value 只依赖它和它之前的内容，追加内容不影响它。
2. 上面假设的模型，缓存改用 8 位数（`bytes_per=1`），5 万 token 占多少？
   答：减半，约 12.2 GiB。
3. 接入 prompt caching 后命中率是 0。系统提示开头是“今天是某年某月某日 时:分:秒”。为什么？怎么改？
   答：每次前缀第一段就不同。把时间移到稳定内容之后，或降低精度。
4. 首字很快但逐字很慢，和首字很慢但逐字很快，各先查什么？
   答：前者查 decode 阶段（批次大小、硬件带宽）；后者查输入长度、缓存命中和排队。
5. 换场景：[agent](agent-loop.md) 每一步都把工具结果追加到历史末尾。这和前缀缓存合得来吗？如果改为每步改写历史开头的摘要呢？
   答：只追加很合适，之前的前缀不变。改开头会让其后缓存全部失效，摘要应该低频做。

## 练习

用上面的函数写一个小计算器：给定显存 80 GiB、模型权重 16 GiB、平均上下文长度，算最多能同时容纳几个请求。完成标准：列出 4 个不同长度的结果，写明忽略了哪些开销。
