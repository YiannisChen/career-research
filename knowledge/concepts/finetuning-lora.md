---
slug: finetuning-lora
title: Finetuning and LoRA
zh: 微调与 LoRA
kind: lesson
short: 冻结原权重，只训练两个小矩阵相乘得到的修正量，用很少参数改变模型行为
importance: background
difficulty: 2
depth: L2
depth_why: 能解释 LoRA 省在哪、限制在哪，判断一个需求是否值得微调；不要求训练大模型
prerequisites: [training-loop, pretraining-posttraining]
related: [rag, llm-evaluation, quantization]
capabilities: [CAP-07]
refs: []
sources:
  - https://arxiv.org/abs/2106.09685
  - https://github.com/huggingface/peft
checked: 2026-12-27
---

## 是什么

**微调**（finetuning）：在已经训练好的模型上，用自己的数据继续训练。**LoRA**（Low-Rank Adaptation，低秩适配）是一种省参数的做法：原权重 `W` 不动，另学两个小矩阵 `B`、`A`，实际使用 `W + (α/r)·B·A`。`r` 是秩，通常远小于矩阵边长；`α` 是缩放系数。

## 为什么需要

一个 `768×768` 的权重矩阵有 589,824 个数。全量微调要为每个数保存梯度和优化器状态，还得为每个任务存一份完整模型。取 `r=8`，`A` 是 `8×768`、`B` 是 `768×8`，合计 12,288 个数，约 2%。

## 最简单的办法

全部参数都继续训练；或者只训练最后的输出层。

## 它哪里不够

全量训练贵，多个任务就要多份模型。只训输出层改不了中间层的行为。LoRA 在很多层都能做修改，但每层只给很小的自由度。

## 怎么工作

```mermaid
flowchart TB
  X["输入 x"] --> W["W x (冻结)"]
  X --> A["A x (降到 r 维)"]
  A --> B["B (A x), 乘缩放"]
  W --> S["相加"]
  B --> S
```

`B` 初始化为 0，所以开始时模型行为和原来完全一样。下面让一个 4×4 线性层学一个已知的修正量，看秩够不够的区别：

```python
import random

def matmul(P, Q):
    return [[sum(a * b for a, b in zip(row, col)) for col in zip(*Q)] for row in P]

n = 4
rng = random.Random(0)
W = [[rng.uniform(-1, 1) for _ in range(n)] for _ in range(n)]
delta = [[0.0] * n for _ in range(n)]
delta[0][0], delta[1][1] = 2.0, 1.0                      # 目标改动的秩是 2
target = [[W[i][j] + delta[i][j] for j in range(n)] for i in range(n)]

def fit(r, steps=3000, lr=0.05, alpha=None):
    scale = (alpha or r) / r
    A = [[rng.gauss(0, 0.1) for _ in range(n)] for _ in range(r)]
    B = [[0.0] * r for _ in range(n)]
    def merged():
        BA = matmul(B, A)
        return [[W[i][j] + scale * BA[i][j] for j in range(n)] for i in range(n)]
    assert merged() == W                                  # B=0: 起点与原模型相同
    for _ in range(steps):
        E = [[m - t for m, t in zip(a, b)] for a, b in zip(merged(), target)]
        gB = matmul(E, [list(c) for c in zip(*A)])        # E Aᵀ
        gA = matmul([list(c) for c in zip(*B)], E)        # Bᵀ E
        B = [[b - lr * scale * g for b, g in zip(x, y)] for x, y in zip(B, gB)]
        A = [[a - lr * scale * g for a, g in zip(x, y)] for x, y in zip(A, gA)]
    loss = sum((m - t) ** 2 for a, b in zip(merged(), target) for m, t in zip(a, b))
    return loss, A, B, merged()

before = [row[:] for row in W]
for r in (1, 2):
    loss, A, B, M = fit(r)
    print(f"r={r} 剩余误差 {loss:.3f}, 可训练 {2 * n * r} / {n * n}")
assert W == before                                        # 原权重没被改

x = [[1.0], [2.0], [3.0], [4.0]]
separate = [[p[0] + q[0]] for p, q in zip(matmul(W, x), matmul(B, matmul(A, x)))]
assert all(abs(a[0] - b[0]) < 1e-9 for a, b in zip(separate, matmul(M, x)))  # 合并前后一致
```

实测输出：

```text
r=1 剩余误差 1.000, 可训练 8 / 16
r=2 剩余误差 0.000, 可训练 16 / 16
```

秩 1 只学到了较大的那个方向，剩下的误差正好是另一个方向（`1²`）。**秩是表达能力的上限**。这个 4×4 例子里 `r=2` 并不省参数，省参数的效果要在大矩阵上才明显。

最后一段断言说明两种部署方式等价：保留 `W` 和小矩阵分开算（方便切换任务），或把 `(α/r)·B·A` 加进 `W`（推理时没有额外一步）。

PyTorch 里自己写一层（示意，不运行）：

```python no-run
import torch, torch.nn as nn

class LoRALinear(nn.Module):
    def __init__(self, base: nn.Linear, r=8, alpha=16):
        super().__init__()
        self.base, self.scale = base, alpha / r
        for p in self.base.parameters():
            p.requires_grad = False
        self.A = nn.Parameter(torch.randn(r, base.in_features) * 0.01)
        self.B = nn.Parameter(torch.zeros(base.out_features, r))

    def forward(self, x):
        return self.base(x) + (x @ self.A.T @ self.B.T) * self.scale
```

### 两类微调任务

| | 分类微调 | 指令微调 |
|---|---|---|
| 数据 | 文本 → 类别 | 指令 → 理想回答 |
| 模型改动 | 换一个小输出层 | 结构不变 |
| 评测 | 准确率、各类召回 | 需要固定任务集和评分标准 |

它们正好对应那本书的第 6、7 章，见[路线图](llm-build-roadmap.md)。

## 取舍

| 需求 | 合适的办法 |
|---|---|
| 事实经常变 | [检索](rag.md)，不是微调 |
| 格式、语气不稳 | 先改提示和[结构化输出](structured-output.md) |
| 提示试尽、有足够标注数据、任务稳定 | 考虑微调 |

做之前先有[评测集](llm-evaluation.md)和基线。微调可能让别的能力变差，要一起测。适配器绑定具体的基座模型和版本，换基座通常要重训。LoRA 省的是可训练参数和相关内存，前向计算仍要跑完整模型。

## 工业应用

- [LoRA 论文](https://arxiv.org/abs/2106.09685)在 GPT-3 175B 上报告可训练参数减少约 1 万倍。
- [Hugging Face PEFT](https://github.com/huggingface/peft) 提供 LoRA 配置和保存、加载适配器的接口。
- 从零实现版见 [LLMs from scratch](https://github.com/rasbt/LLMs-from-scratch) 附录 E。

## 理解检查

1. `B` 为什么初始化为 0 而 `A` 不也设为 0？
   答：`B=0` 保证起点与原模型一致；两个都为 0 时两者梯度都是 0，永远学不动。
2. `4096×4096` 的层用 `r=16`，可训练参数是多少、占比多少？
   答：2×4096×16=131,072，占 16,777,216 的约 0.8%。
3. 上面 `r=1` 的误差为什么降不到 0？
   答：目标改动的秩是 2，秩 1 的乘积表达不出来。
4. 换场景：团队想让模型记住每天更新的库存，打算每晚做一次 LoRA。你怎么看？
   答：不合适。事实更新应查库存接口或检索；每晚训练成本高、难验证，也不保证记准。
