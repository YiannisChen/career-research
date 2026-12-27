---
slug: training-loop
title: The Training Loop
zh: 训练循环
kind: lesson
short: 前向算损失、反向算梯度、优化器改参数，反复进行并用没见过的数据检查
importance: core
difficulty: 2
depth: L3
depth_why: 能写出并排查一个训练循环，看损失曲线能判断没学到、发散还是过拟合
prerequisites: [implement-gpt]
related: [pretraining-posttraining, finetuning-lora, llm-evaluation]
capabilities: [CAP-04, CAP-07]
refs: []
sources:
  - https://arxiv.org/abs/1711.05101
  - https://github.com/karpathy/micrograd
checked: 2026-12-27
---

## 是什么

训练就是循环做四步：**前向**算出预测和损失，**反向**算出每个参数的梯度（改它一点损失变多少），**优化器**按梯度改参数，清空梯度再来。

## 为什么需要

[手写 GPT](implement-gpt.md) 的参数是随机数，输出是噪声。要让几千到几十亿个数各自往正确方向挪，需要一套机械化的办法。

## 最简单的办法

每次随机改一个参数，损失变小就保留。

## 它哪里不够

一次只试一个参数，参数一多就没有尽头。梯度能一次反向计算就告诉**所有**参数该往哪挪。

## 怎么工作

语言模型的损失是 **cross-entropy**（交叉熵）：正确的下一个 token 被赋予概率 `p`，损失是 `-ln p`。标签就是输入右移一位，不需要人工标注。

梯度用链式法则从损失往回传，叫**反向传播**。下面写一个只处理标量的自动求导，用它训练一个“看前两个字符猜下一个”的小模型（不是 Transformer，目的是看清循环本身）：

```python
import math, random

class Value:
    def __init__(self, data, parents=(), grads=()):
        self.data, self.grad, self.parents, self.local = data, 0.0, parents, grads
    def __add__(self, o):
        return Value(self.data + o.data, (self, o), (1.0, 1.0))
    def __mul__(self, o):
        return Value(self.data * o.data, (self, o), (o.data, self.data))
    def exp(self):
        e = math.exp(self.data); return Value(e, (self,), (e,))
    def log(self):
        return Value(math.log(self.data), (self,), (1 / self.data,))
    def inv(self):
        return Value(1 / self.data, (self,), (-1 / self.data ** 2,))
    def backward(self):
        order, seen = [], set()
        def visit(v):
            if v not in seen:
                seen.add(v)
                for p in v.parents: visit(p)
                order.append(v)
        visit(self)
        self.grad = 1.0
        for v in reversed(order):
            for p, g in zip(v.parents, v.local):
                p.grad += g * v.grad          # 累加, 不是覆盖

text = "abac" * 5
chars = sorted(set(text)); V = len(chars)
data = [(chars.index(text[i]), chars.index(text[i + 1]), chars.index(text[i + 2]))
        for i in range(len(text) - 2)]
train_set, val_set = data[:12], data[12:]

rng = random.Random(0)
params = [Value(rng.uniform(-0.01, 0.01)) for _ in range(2 * V * V)]

def loss_of(rows):
    total = Value(0.0)
    for a, b, target in rows:
        logits = [params[a * V + k] + params[V * V + b * V + k] for k in range(V)]
        exps = [z.exp() for z in logits]
        s = exps[0]
        for e in exps[1:]:
            s = s + e
        total = total + (exps[target] * s.inv()).log() * Value(-1.0)
    return total * Value(1 / len(rows))

# 梯度检查: 解析梯度应当等于数值差分
loss_of(train_set).backward()
i, h = max(range(len(params)), key=lambda k: abs(params[k].grad)), 1e-5
analytic, old = params[i].grad, params[i].data
params[i].data = old + h; up = loss_of(train_set).data
params[i].data = old - h; down = loss_of(train_set).data
params[i].data = old
assert abs((up - down) / (2 * h) - analytic) < 1e-6

start = loss_of(train_set).data
for step in range(201):
    for p in params: p.grad = 0.0            # 清零
    loss = loss_of(train_set)                # 前向
    loss.backward()                          # 反向
    if step % 50 == 0:                       # 更新前记录两个损失
        print(step, f"train {loss.data:.3f}  val {loss_of(val_set).data:.3f}")
    for p in params: p.data -= 1.0 * p.grad  # 更新
assert abs(start - math.log(V)) < 0.05 and loss.data < 0.05
```

实测输出：

```text
0 train 1.101  val 1.101
50 train 0.033  val 0.033
100 train 0.016  val 0.016
150 train 0.011  val 0.011
200 train 0.008  val 0.008
```

起点约等于 `ln 3 ≈ 1.099`：三个字符各猜约 1/3。训练和验证损失相同，是因为文本完全周期，验证部分没有任何新东西；这样的验证集什么也说明不了。真实数据上两条曲线会分开。

### 读损失曲线

| 现象 | 可能原因 | 先做什么 |
|---|---|---|
| 一直停在 `ln V` 附近 | 梯度没传到、学习率过小、忘了更新 | 打印梯度大小 |
| 变大或出现 `nan` | 学习率过大、数值溢出 | 调小学习率，裁剪梯度 |
| train 降、val 升 | 过拟合 | 加数据、早停、减小模型 |
| 降得快得不像话 | 标签泄漏或偷看未来 | 查掩码和数据切分 |

写新模型时的第一个测试：**让它过拟合一个很小的批次**。连几条数据都记不住，就是代码有错。

### 实际训练多出来的东西

- **Mini-batch**：每步只取一小批样本，梯度有噪声但便宜得多。
- **AdamW**：按每个参数的历史梯度自适应步长，并把 weight decay（让权重向 0 收缩）和梯度更新分开做，见[论文](https://arxiv.org/abs/1711.05101)。
- **学习率调度**：开头从小升起（warmup），之后逐渐下降。
- **梯度裁剪**：梯度整体过长时按比例缩短。
- **Checkpoint**（检查点）：保存参数**和**优化器状态、步数、数据位置。只存参数，恢复后走的不是同一条轨迹。长任务怎样从中断处继续，另见 [Durable Execution](durable-execution.md)。

PyTorch 的标准写法（示意，不运行）：

```python no-run
import torch
import torch.nn.functional as F

opt = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.1)
for x, y in train_loader:                     # y 是 x 右移一位
    model.train()
    logits = model(x)                         # (B, T, V)
    loss = F.cross_entropy(logits.flatten(0, 1), y.flatten())
    opt.zero_grad()
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    opt.step()

model.eval()
with torch.no_grad():
    val = sum(F.cross_entropy(model(x).flatten(0, 1), y.flatten()).item()
              for x, y in val_loader) / len(val_loader)
```

超参数数值只是占位。`cross_entropy` 直接收 logits，不要先做 softmax。

## 取舍

| 旋钮 | 调大的好处 | 代价 |
|---|---|---|
| 学习率 | 收敛快 | 容易发散 |
| batch | 梯度稳、硬件利用高 | 占显存，每轮更新次数少 |
| 训练步数 | 损失更低 | 成本，过拟合 |

玩具与生产的差别很大：大模型预训练要在很多加速卡上切分模型和数据，还要处理设备故障。本页不覆盖。

## 工业应用

- [micrograd](https://github.com/karpathy/micrograd) 是一个很小的标量自动求导库，适合对照上面的 `Value`。
- [LLMs from scratch](https://github.com/rasbt/LLMs-from-scratch) 第 5 章做预训练，附录 D 讲训练循环的改进。
- 损失下降不等于任务变好，另需[固定评测集](llm-evaluation.md)。

## 理解检查

1. 为什么每步要清零梯度？
   答：反向传播是累加的，不清零就把历次梯度叠在一起，步子越来越偏。
2. `Value.backward` 里为什么按拓扑逆序处理？
   答：一个节点的梯度要等所有用到它的节点都算完才完整。
3. 词表 50,000，第一步损失约应是多少？
   答：ln 50000 ≈ 10.8。
4. 换场景：训练中断后从参数文件恢复，损失突然跳高一截。可能漏存了什么？
   答：优化器状态（如 AdamW 的动量）和学习率调度的步数。

## 练习

在上面代码上：加 mini-batch（固定随机种子）和梯度裁剪；把文本换成一段不完全周期的内容，让 val 明显高于 train。完成标准：梯度检查通过；能过拟合 4 条数据到损失低于 0.05；故意删掉清零那一行，然后在第二步之后重做梯度检查，能指出 `p.grad` 与数值差分对不上（只看损失曲线不一定看得出来，这个玩具例子里反而降得更快）。
