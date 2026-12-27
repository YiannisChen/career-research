---
slug: attention-transformer
title: Attention and Transformer
zh: Attention 与 Transformer
kind: lesson
short: 让每个位置按相关程度从其他位置取信息的网络结构，现在大语言模型的基础
importance: useful
difficulty: 2
depth: L2
depth_why: 能讲清 query、key、value 在算什么，以及长上下文为什么变贵；不需要会训练模型
prerequisites: [embeddings]
related: [context-window-kv-cache, pretraining-posttraining, inference-serving]
capabilities: [CAP-12]
refs: []
sources:
  - https://arxiv.org/abs/1706.03762
checked: 2026-12-27
---

## 是什么

**Transformer** 是一种神经网络结构，核心操作叫 **attention**（注意力）：处理某个位置时，计算它和其他位置的相关程度，按这个权重把别处的信息加进来。它由 [Attention Is All You Need](https://arxiv.org/abs/1706.03762) 提出，原本用于翻译。

## 为什么需要

句子：“小王把杯子放进箱子，因为**它**太小了。”“它”指杯子还是箱子？改成“因为它太大了”答案就变了。一个 [token](tokens-tokenization.md) 的含义取决于别处的 token，而且可能隔得很远。

## 最简单的办法

每个 token 查表得到一个固定向量（见 [Embedding](embeddings.md)），直接拿去预测下一个 token。

## 它哪里不够

固定向量不看上下文，“它”在任何句子里都一样。

改进一步是 RNN（Recurrent Neural Network，循环神经网络）：从左到右读，维护一个状态。问题是远处的信息要经过很多步传递，容易被冲淡；而且必须一步接一步算，无法并行。

Attention 的想法是跳过接力：**每个位置直接看所有需要看的位置**。

## 怎么工作

每个位置由自己的向量算出三个新向量：

- **query**（查询）：我在找什么。
- **key**（键）：我能被什么找到。
- **value**（值）：被选中时交出什么。

名字来自字典查找（类比）。区别是这里不做精确匹配，而是和**所有** key 打分，按分数比例混合 value：

1. 打分：`score = q · k / √d`，`d` 是维度。除以 `√d` 防止维度大时分数过大、权重全挤到一个位置上。
2. 归一化：`softmax` 把分数变成和为 1 的正权重。
3. 输出：按权重加权求和 value。

```python
import math

def softmax(xs):
    m = max(xs)
    e = [math.exp(x - m) for x in xs]
    return [v / sum(e) for v in e]

def attend(i, Q, K, V, causal=True):
    last = i + 1 if causal else len(K)
    d = len(Q[i])
    w = softmax([sum(a * b for a, b in zip(Q[i], K[j])) / math.sqrt(d) for j in range(last)])
    out = [sum(w[j] * V[j][c] for j in range(last)) for c in range(len(V[0]))]
    return [round(x, 2) for x in w], [round(x, 2) for x in out]

# 三个位置：杯子、箱子、它。数值是手写的，真实模型里由训练得到
K = [[2, 0], [0, 2], [1, 1]]
V = [[1, 0], [0, 1], [0, 0]]
Q = [[1, 1], [1, 1], [3, 0]]
print(attend(2, Q, K, V))
```

实测输出：

```text
([0.88, 0.01, 0.11], [0.88, 0.01])
```

“它”的 query 和“杯子”的 key 最对得上，输出主要是杯子的 value。

拆开看分数：“它”的 query 是 `[3, 0]`，和三个 key 的点积是 6、0、3，除以 √2 约为 4.24、0、2.12。softmax 是指数放大，所以 4.24 对 2.12 的差距变成 0.88 对 0.11。三份权重决定三份 value 怎样混合。

真实模型里 query、key、value 是输入向量分别乘三个可学习的矩阵得到的。没有人指定“代词要找名词”，这类行为是为了把下一个词预测准而在训练中形成的。

**Causal mask**（因果掩码）：语言模型预测下一个 token，所以位置 `i` 只能看 `0..i`，不能偷看后面。代码里的 `causal=True` 就是它。

### 从一次 attention 到整个模型

```mermaid
flowchart TB
  A["token 编号"] --> B["查表成向量 + 位置信息"]
  B --> C["Attention: 位置间交换信息"]
  C --> D["前馈网络: 每个位置各自加工"]
  D --> E["输出各 token 的分数"]
```

C 和 D 合起来是一层，实际模型堆叠很多层。补充三点：

- **Multi-head**：并行做多组 attention，各组可以关注不同关系。
- **位置信息**：attention 本身不在乎顺序，必须额外告诉模型谁在前谁在后。
- **残差连接和归一化**：让很深的网络训得动，这里不展开。

### 代价

`n` 个 token，每个要和之前所有位置打分，计算量按 n² 增长（见[复杂度分析](complexity-analysis.md)）。1,000 个 token 约 50 万对，10 万个 token 约 50 亿对，长度乘 100，成本乘 1 万。生成时靠缓存避免重复计算，见[上下文窗口与 KV Cache](context-window-kv-cache.md)。

## 取舍

| 得到 | 付出 |
|---|---|
| 任意两个位置一步直达 | 代价随长度平方增长 |
| 训练时所有位置可并行 | 生成时仍要一个 token 一个 token 出 |

权重能可视化，但不要把“注意力高”直接当作模型的解释。

## 工业应用

- **原始 Transformer** 是编码器加解码器结构。[论文](https://arxiv.org/abs/1706.03762)的实验是机器翻译。今天常见的文本生成模型多为只保留解码器的变体。
- 想亲手实现：[LLMs from scratch](https://github.com/rasbt/LLMs-from-scratch) 和 [nn-zero-to-hero](https://github.com/karpathy/nn-zero-to-hero) 从基础写到能生成文本的模型。

模型的参数从哪来，见[预训练与后训练](pretraining-posttraining.md)。

## 理解检查

1. query、key、value 各自的作用？
   答：query 和 key 打分决定权重，value 是按权重混合出来的内容。
2. 为什么语言模型需要 causal mask？
   答：训练时要预测下一个 token，看到后面就等于看到答案；生成时后面本来也不存在。
3. 上下文从 2 万 token 增到 8 万，完整算一遍 attention 的对数大约变几倍？
   答：长度 4 倍，对数约 16 倍。
4. 换场景：去掉位置信息，“狗咬人”和“人咬狗”在不加掩码的 attention 里会怎样？
   答：attention 只看内容集合，各 token 得到的结果不随顺序改变，模型分不清两句。
