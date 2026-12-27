---
slug: implement-gpt
title: Implementing a GPT
zh: 手写 GPT 前向计算
kind: lesson
short: 查表、加位置、堆叠 attention 和前馈层、输出词表分数，就是一个解码器语言模型
importance: useful
difficulty: 3
depth: L3
depth_why: 能对着空白画出数据流和每步形状，能装出可运行的前向并用性质测试排错
prerequisites: [implement-attention]
related: [bpe-tokenizer, training-loop, sampling-decoding, context-window-kv-cache]
capabilities: [CAP-02, CAP-04]
refs: []
sources:
  - https://arxiv.org/abs/1706.03762
  - https://github.com/rasbt/LLMs-from-scratch
checked: 2026-12-27
---

## 是什么

GPT 类模型是“只有解码器”的 Transformer：输入一串 token 编号，每个位置输出一个长度等于词表大小的分数向量（logits），用来预测下一个 token。

## 为什么需要

有了[手写的 attention](implement-attention.md)，还不能预测任何东西：它输入向量、输出向量。需要前后各接一段，并且能堆很多层而不失控。

## 最简单的办法

查表得到向量，直接乘一个矩阵得到词表分数。

## 它哪里不够

- 每个位置只看自己，等于只根据当前 token 猜下一个。→ 加 attention。
- attention 只是加权平均 value，缺少逐位置的非线性加工。→ 加前馈网络。
- attention 不在乎顺序。→ 加位置信息。
- 层数一多，信号和梯度容易消失或放大。→ 加残差连接和归一化。

## 怎么工作

```mermaid
flowchart TB
  I["token 编号"] --> E["词向量 + 位置向量"]
  E --> A["x = x + Attention(Norm x)"]
  A --> F["x = x + FFN(Norm x)"]
  F -->|重复 N 层| A
  F --> N["最后一次 Norm"]
  N --> H["乘输出矩阵得 logits"]
```

- **残差连接**：`x + f(x)`。每层只学一个修正量，梯度有一条直通路径。
- **LayerNorm**（层归一化）：把单个位置的向量调成均值 0、方差 1（再乘可学习的缩放和偏移）。上图把它放在子层之前（pre-norm）；[原始论文](https://arxiv.org/abs/1706.03762)放在相加之后。
- **FFN**（Feed-Forward Network，前馈网络）：每个位置独立过两层线性变换，中间加非线性。常见中间宽度是 `4d`。

下面是一个单头、无偏置的玩具 GPT，参数随机：

```python
import math, random

rng = random.Random(0)
def rand(r, c):
    return [[rng.gauss(0, 0.02) for _ in range(c)] for _ in range(r)]

def linear(x, W):                      # x: d_in, W: d_out x d_in
    return [sum(w * v for w, v in zip(row, x)) for row in W]

def softmax(xs):
    m = max(xs); e = [math.exp(x - m) for x in xs]; s = sum(e)
    return [v / s for v in e]

def norm(x):
    mu = sum(x) / len(x)
    var = sum((v - mu) ** 2 for v in x) / len(x)
    return [(v - mu) / math.sqrt(var + 1e-5) for v in x]

def add(a, b):
    return [x + y for x, y in zip(a, b)]

def block(X, p):
    N = [norm(x) for x in X]
    Q, K, V = ([linear(x, p[n]) for x in N] for n in ("q", "k", "v"))
    out = []
    for i, x in enumerate(X):
        w = softmax([sum(a * b for a, b in zip(Q[i], K[j])) / math.sqrt(len(x)) for j in range(i + 1)])
        mixed = [sum(w[j] * V[j][c] for j in range(i + 1)) for c in range(len(x))]
        out.append(add(x, linear(mixed, p["o"])))
    return [add(x, linear([max(0.0, h) for h in linear(norm(x), p["up"])], p["down"])) for x in out]

V, T_MAX, d, n_layers = 20, 8, 8, 2
tok, pos = rand(V, d), rand(T_MAX, d)
layers = [{**{n: rand(d, d) for n in "qkvo"}, "up": rand(4 * d, d), "down": rand(d, 4 * d)}
          for _ in range(n_layers)]
head = rand(V, d)

def forward(ids):
    assert 0 < len(ids) <= T_MAX, "超出位置表"
    X = [add(tok[t], pos[i]) for i, t in enumerate(ids)]
    for p in layers:
        X = block(X, p)
    return [linear(norm(x), head) for x in X]

def generate(ids, n):
    for _ in range(n):
        last = forward(ids[-T_MAX:])[-1]
        ids = ids + [max(range(V), key=last.__getitem__)]
    return ids

a = forward([1, 2, 3, 4])
b = forward([1, 2, 3, 9])
assert len(a) == 4 and len(a[0]) == V
assert a[:3] == b[:3] and a[3] != b[3]                 # 不偷看未来
loss = -sum(math.log(softmax(a[i])[t]) for i, t in enumerate([2, 3, 4])) / 3
print(f"未训练损失 {loss:.3f}, ln(V) = {math.log(V):.3f}")
assert abs(loss - math.log(V)) < 0.1
assert len(generate([1], 12)) == 13                    # 超过 T_MAX 时裁掉旧内容
```

实测输出：

```text
未训练损失 2.965, ln(V) = 2.996
```

这是很好的体检：随机模型应当对 20 个 token 几乎一视同仁，损失约等于 `ln 20`。如果初始损失高很多，多半是初始化太大，让模型一开始就很偏向某些 token。反过来，损失正常不代表标签对齐了：输出近似均匀时，标签错位算出来的损失也是 `ln V`，要单独检查。

### 参数量可以手算

真实规模只是把同样的结构放大。按 `d=768`、12 层、词表 50257、位置 1024、带偏置、输出层与词向量共享权重（weight tying）来算：

```python
V, T, d, L = 50257, 1024, 768, 12
attn = (3 * d * d + 3 * d) + (d * d + d)
ffn = (d * 4 * d + 4 * d) + (4 * d * d + d)
norms = 2 * 2 * d
total = V * d + T * d + L * (attn + ffn + norms) + 2 * d
print(f"{total:,}")
assert total == 124_439_808
```

实测输出：

```text
124,439,808
```

约 1.24 亿参数，每个用 4 字节浮点存约 0.5 GB。FFN 占了每层的大头。

### PyTorch 版本

示意代码，不在检查器里运行；`CausalSelfAttention` 见[上一页](implement-attention.md)：

```python no-run
import torch, torch.nn as nn

class Block(nn.Module):
    def __init__(self, d, h):
        super().__init__()
        self.n1, self.n2 = nn.LayerNorm(d), nn.LayerNorm(d)
        self.attn = CausalSelfAttention(d, h)
        self.ffn = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d))

    def forward(self, x):
        x = x + self.attn(self.n1(x))
        return x + self.ffn(self.n2(x))

class GPT(nn.Module):
    def __init__(self, V, T, d, h, L):
        super().__init__()
        self.tok, self.pos = nn.Embedding(V, d), nn.Embedding(T, d)
        self.blocks = nn.ModuleList(Block(d, h) for _ in range(L))
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, V, bias=False)

    def forward(self, ids):                                   # (B, T)
        x = self.tok(ids) + self.pos(torch.arange(ids.shape[1], device=ids.device))
        for block in self.blocks:
            x = block(x)
        return self.head(self.norm(x))                        # (B, T, V)
```

### 玩具和生产模型差在哪

生产模型在位置编码、归一化、激活函数和 attention 变体上常有不同做法，并依赖 [KV cache](context-window-kv-cache.md)、[批处理](inference-serving.md)和[量化](quantization.md)才跑得起。本页的 `generate` 每步整段重算，只适合学习。随机参数生成的内容没有意义，要靠[训练](training-loop.md)。

## 取舍

| 加大 | 得到 | 付出 |
|---|---|---|
| 层数、宽度 | 表达能力 | 参数、显存、延迟 |
| 位置上限 | 能看更长内容 | attention 代价随长度平方 |
| 词表 | 序列更短 | embedding 表更大 |

## 工业应用

- [LLMs from scratch](https://github.com/rasbt/LLMs-from-scratch) 第 4 章用 PyTorch 实现 GPT 模型，仓库的附加材料还有若干开源模型结构的实现。
- 读参数配置时，层数、宽度、头数、词表、上下文长度这五个数就能解释大部分显存需求。

## 理解检查

1. 为什么只取最后一个位置的 logits 来生成？
   答：位置 i 预测第 i+1 个 token，要续写的是最后一个位置之后。
2. 去掉位置向量，模型还知道顺序吗？
   答：只有一层时，某个位置对它看到的前缀只做加权求和，分不出前缀内部的先后。叠多层后，因果掩码会让模型间接得到一部分顺序线索，但不如直接给出可靠，本页的做法是显式加位置向量。
3. 初始损失是 9.8，词表 20。说明什么？
   答：远大于 ln 20≈3，模型一开始就很自信地猜错；查初始化和输出分数的尺度。标签错位不会让均匀的输出损失变高，不能靠这个数发现。
4. 换场景：词表从 5 万扩到 10 万、`d=768`、权重共享，参数多多少？
   答：约 5 万×768≈3,840 万。

## 练习

在玩具版上做三件事：改成多头；让 `head` 复用 `tok`（权重共享）；写一个统计实际参数个数的函数，与公式核对。完成标准：原有断言仍通过（共享权重后初始损失仍接近 `ln V`），且 `forward([])` 和超长输入都按预期报错。
