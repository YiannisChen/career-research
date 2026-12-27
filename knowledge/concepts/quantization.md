---
slug: quantization
title: Quantization
zh: 量化
kind: lesson
short: 用更少的比特存模型里的数，换更小的显存和更快的速度，代价是一点精度
importance: background
difficulty: 2
depth: L1
depth_why: 知道它省什么、损失什么，选量化版本后会自己评测
prerequisites: [inference-serving]
related: [context-window-kv-cache, llm-evaluation]
capabilities: [CAP-10]
refs: []
sources:
  - https://arxiv.org/abs/2208.07339
  - https://arxiv.org/abs/2210.17323
  - https://github.com/ggml-org/llama.cpp
checked: 2026-12-27
---

## 是什么

模型参数原本是 16 位浮点数。**量化**（quantization）是改用更少的位数近似存储，例如 8 位或 4 位整数。

## 为什么需要

一个 70 亿参数的模型，16 位时每个参数 2 字节，权重约 14 GB，还没算 [KV cache](context-window-kv-cache.md)。一台 8 GB 显存的机器放不下。4 位时约 3.5 GB。

## 最简单的办法

把一组数按最大绝对值缩放到整数范围，存整数和一个缩放系数 `scale`，用时乘回来。

## 它哪里不够

只要组里有一个特别大的数（离群值），`scale` 就被撑大，其余小数全挤到 0 附近。

```python
def roundtrip(xs, bits=4):
    top = 2 ** (bits - 1) - 1
    scale = max(map(abs, xs)) / top
    return [round(round(x / scale) * scale, 3) for x in xs]

print(roundtrip([0.11, -0.23, 0.31, -0.07]))
print(roundtrip([0.11, -0.23, 0.31, -6.0]))
```

实测输出：

```text
[0.089, -0.221, 0.31, -0.089]
[0.0, 0.0, 0.0, -6.0]
```

## 怎么工作

改进都是在对付这个误差：

- **分小组各用各的 scale**，离群值只影响自己那组。
- **把离群部分单独用高精度算**。[LLM.int8()](https://arxiv.org/abs/2208.07339) 观察到 Transformer 里有系统性的离群特征，绝大多数用 8 位、少数用 16 位，显存约减半。
- **量化时补偿误差**。[GPTQ](https://arxiv.org/abs/2210.17323) 在训练完成后逐层调整，把权重降到 3–4 位，论文称精度损失可忽略（针对它测的模型和任务）。

量化权重省显存，decode 受显存带宽限制，所以读得少也就更快。KV cache 和激活值也可以量化。

选版本时先算账：权重大小约等于参数量乘以每个参数的字节数，再加上缓存和运行时开销。装得下之后，才轮到比较质量和速度。位数从 16 降到 8 通常比较稳妥，再往下降，方法好坏和任务难度的影响会越来越明显（这是一般经验，以实测为准）。

## 取舍

| 得到 | 付出 |
|---|---|
| 更小的显存，能跑更大的模型或更大的批次 | 质量可能下降，且下降不均匀 |
| 常常更快 | 解量化有开销，是否更快取决于硬件和实现 |

通用排行榜分数掉得少，不代表你的任务掉得少。用自己的[评测集](llm-evaluation.md)对比原版和量化版。

## 工业应用

[llama.cpp](https://github.com/ggml-org/llama.cpp) 支持 1.5 到 8 位的多种整数量化，用于在普通机器上本地推理。推理服务框架里的支持见[推理服务](inference-serving.md)。

## 理解检查

1. 130 亿参数模型用 8 位存，权重约多大？
   答：每参数 1 字节，约 13 GB，不含缓存等开销。
2. 为什么一个离群值会毁掉一组的量化？
   答：它决定了 scale，其他小数除以大 scale 后都舍入为 0。
3. 换场景：量化后闲聊正常，代码生成错误变多。怎么确认并决定？
   答：用同一组代码题跑两个版本比通过率，按差距和省下的成本决定。
