---
slug: implement-attention
title: Implementing Self-Attention
zh: 手写 Self-Attention
kind: lesson
short: 把打分、掩码、softmax、加权求和、多头拼接写成代码，并用测试证明没有偷看未来
importance: core
difficulty: 2
depth: L4
depth_why: 能从空白实现带因果掩码的多头 attention，写出能抓住漏掩码和维度错误的测试
prerequisites: [attention-transformer]
related: [implement-gpt, context-window-kv-cache, complexity-analysis]
capabilities: [CAP-02, CAP-04]
refs: []
sources:
  - https://arxiv.org/abs/1706.03762
checked: 2026-12-27
---

## 是什么

[Attention 与 Transformer](attention-transformer.md) 讲了 query、key、value 的含义。这页把整个计算写成代码：输入 `T` 个位置、每个 `d` 维的向量，输出同样形状。

## 为什么需要

attention 的错误大多**不报错**。漏掉因果掩码，程序照跑，训练损失还降得特别快，因为模型直接看到了答案；生成时却是胡话。只有写测试才能发现。

## 最简单的办法

每个位置取前面所有向量的平均值。

## 它哪里不够

平均不挑对象：相关的和无关的权重一样。需要让权重由内容决定，而且可以学习。

## 怎么工作

设输入矩阵 `X` 是 `T×d`。三个可学习矩阵把它投影成 `Q`、`K`、`V`，然后：

`Attention(Q, K, V) = softmax(Q Kᵀ / √d_k + mask) V`

```mermaid
flowchart TB
  X["X: T x d"] --> QKV["乘三个矩阵得 Q K V"]
  QKV --> S["打分 Q K转置 / 根号 d_k"]
  S --> M["未来位置设为负无穷"]
  M --> W["每行 softmax"]
  W --> O["乘 V, 拼接各头, 再投影"]
```

两个细节：

- **掩码加在 softmax 之前**。设成负无穷，softmax 后权重恰好是 0，且每行仍和为 1。先 softmax 再清零，行和就小于 1 了。
- **除以 √d_k**（`d_k` 是每个头的维度）。维度越大，点积的波动越大，softmax 会几乎全压在一个位置，梯度变得很小。

**Multi-head**（多头）：把 `d` 维分给 `h` 个头，每头 `d/h` 维各自算一遍，结果拼回 `d` 维，再乘输出矩阵混合。总计算量和单头同一量级，但各头可以关注不同关系。

```python
import math, random

def matmul(A, B):
    return [[sum(a * b for a, b in zip(row, col)) for col in zip(*B)] for row in A]

def softmax(xs):
    m = max(xs)
    e = [math.exp(x - m) for x in xs]
    s = sum(e)
    return [v / s for v in e]

def head(Q, K, V, causal):
    d = len(Q[0])
    W = []
    for i, q in enumerate(Q):
        scores = [sum(a * b for a, b in zip(q, k)) / math.sqrt(d)
                  if (j <= i or not causal) else float("-inf") for j, k in enumerate(K)]
        W.append(softmax(scores))
    return matmul(W, V), W

def multi_head(X, Wq, Wk, Wv, Wo, n_heads, causal=True):
    d = len(X[0])
    assert d % n_heads == 0, "d 必须能被头数整除"
    size = d // n_heads
    Q, K, V = matmul(X, Wq), matmul(X, Wk), matmul(X, Wv)
    outs, weights = [], []
    for h in range(n_heads):
        cut = lambda M: [row[h * size:(h + 1) * size] for row in M]
        out, W = head(cut(Q), cut(K), cut(V), causal)
        outs.append(out); weights.append(W)
    joined = [sum((o[i] for o in outs), []) for i in range(len(X))]
    return matmul(joined, Wo), weights

rng = random.Random(0)
def rand(r, c):
    return [[rng.uniform(-1, 1) for _ in range(c)] for _ in range(r)]

T, d = 4, 6
X = rand(T, d)
params = [rand(d, d) for _ in range(4)]
out, weights = multi_head(X, *params, n_heads=2)

assert len(out) == T and len(out[0]) == d
for W in weights:
    for i, row in enumerate(W):
        assert abs(sum(row) - 1) < 1e-9
        assert all(w == 0 for w in row[i + 1:])

def changed_rows(causal):
    a, _ = multi_head(X, *params, n_heads=2, causal=causal)
    X2 = X[:-1] + rand(1, d)          # 只换最后一个位置
    b, _ = multi_head(X2, *params, n_heads=2, causal=causal)
    return [i for i in range(T) if a[i] != b[i]]

print("有掩码时改变的行:", changed_rows(True))
print("无掩码时改变的行:", changed_rows(False))
```

实测输出：

```text
有掩码时改变的行: [3]
无掩码时改变的行: [0, 1, 2, 3]
```

这个“改未来、看过去”的测试是最值钱的一个：它不依赖任何具体数值，却能抓住掩码漏掉、掩码方向写反等错误。它也有抓不到的：把 `Q` 和 `K` 用反，照样通过形状、行和、因果性检查，要靠一个手算过数值的小例子。

### PyTorch 版本

同样的计算在 PyTorch 里是张量操作，多了批次维。下面是写法示意，本页检查器不运行它：

```python no-run
import math, torch
import torch.nn as nn

class CausalSelfAttention(nn.Module):
    def __init__(self, d, n_heads):
        super().__init__()
        assert d % n_heads == 0
        self.h = n_heads
        self.qkv = nn.Linear(d, 3 * d)
        self.out = nn.Linear(d, d)

    def forward(self, x):                      # (B, T, d)
        B, T, d = x.shape
        q, k, v = self.qkv(x).split(d, dim=-1)
        q, k, v = (t.view(B, T, self.h, d // self.h).transpose(1, 2) for t in (q, k, v))
        s = q @ k.transpose(-2, -1) / math.sqrt(d // self.h)   # (B, h, T, T)
        future = torch.ones(T, T, dtype=torch.bool, device=x.device).triu(1)
        w = s.masked_fill(future, float("-inf")).softmax(dim=-1)
        return self.out((w @ v).transpose(1, 2).reshape(B, T, d))
```

`view` 加 `transpose` 就是上面的 `cut`：把 `d` 切给各头。漏掉最后的 `transpose(1, 2)`，形状仍然是 `(B, T, d)`，内容却错位了，又一个不报错的 bug。

### 和生产实现的差别

玩具版每次把整段重算。生成时真实系统缓存已算过的 key 和 value，见 [KV Cache](context-window-kv-cache.md)；GPU 上还会用专门优化过的 attention 内核。计算量随 `T²` 增长这一点不变（见[复杂度分析](complexity-analysis.md)）。

## 取舍

| 选择 | 得到 | 付出 |
|---|---|---|
| 头数多 | 能分开关注多种关系 | 每头维度变小 |
| 完整 attention | 任意两位置直达 | 时间和权重矩阵随 `T²` |
| 缓存 K、V | 生成快 | 占显存 |

## 工业应用

- 缩放点积和多头的定义见 [Attention Is All You Need](https://arxiv.org/abs/1706.03762)。
- PyTorch 的逐步实现见 [LLMs from scratch](https://github.com/rasbt/LLMs-from-scratch) 第 3 章。
- 下一步把它装进完整模型：[手写 GPT](implement-gpt.md)。

## 理解检查

1. 掩码为什么用负无穷并放在 softmax 之前？
   答：这样被挡位置权重恰好为 0，其余权重仍和为 1。
2. 训练损失降得异常快、生成却很差，先查什么？
   答：查是否偷看未来（漏掩码或标签没错开一位），用“改未来 token、过去输出应不变”的测试。
3. `d=768`、12 个头，每头几维？`d=10`、3 个头呢？
   答：64 维。10 不能被 3 整除，应直接报错。
4. 换场景：做文本分类的编码器需要因果掩码吗？
   答：不需要。整句已知，每个位置看前后文更有利；但要用掩码挡住 padding（补齐用的占位）。

## 练习

从空白实现 `head` 和 `multi_head`（只用标准库）。必须通过：

- 输出形状 `T×d`；每行权重和为 1。
- 改最后一个位置，前面各行输出完全不变。
- `T=1` 时权重是 `[1.0]`。
- `d` 不能被头数整除时抛错。
- 把分数整体放大 1000 倍不出现溢出（检查 softmax 是否先减最大值）。

再故意做三个错误：去掉掩码、掩码条件写成 `j < i`、不除 `√d_k`。完成标准：能说出哪个测试抓得住哪个错误，抓不住的补上测试（`j < i` 会让第 0 行全是负无穷）。
