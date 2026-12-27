---
slug: sampling-decoding
title: Sampling and Decoding
zh: 采样与解码
kind: lesson
short: 模型每一步只给出下一个 token 的概率，怎么从中挑一个决定了输出的稳定与多样
importance: core
difficulty: 1
depth: L2
depth_why: 能解释 temperature、top-p 在改什么，知道温度为 0 不保证结果一致，并据此设计测试
prerequisites: [tokens-tokenization]
related: [structured-output, llm-evaluation, inference-serving]
capabilities: [CAP-07]
refs: []
sources:
  - https://arxiv.org/abs/1904.09751
  - https://platform.claude.com/docs/en/resources/glossary
checked: 2026-12-27
---

## 是什么

模型并不“输出一句话”。每一步它给词表里的每个 [token](tokens-tokenization.md) 打一个分数（叫 **logit**），经 softmax 变成概率。**解码**就是按某种规则从中选一个，接到输入后面，再算下一步，直到选中结束标记或到达长度上限。

```mermaid
flowchart TB
  A["已有的 token"] --> B["模型算出下一个 token 的概率"]
  B --> C["按规则选一个"]
  C --> D{"结束标记或达到上限?"}
  D -->|否| A
  D -->|是| E["返回文本"]
```

## 为什么需要

同一个提示“给这个周末活动起个标题”，你点三次得到三个答案；而另一个功能把发票金额抽成 JSON，你希望每次都一样。两种需求靠的是同一组旋钮。

## 最简单的办法

**贪心解码**（greedy decoding）：每一步都选概率最大的那个。

## 它哪里不够

想要多个候选时它给不出来。而且长文本里容易空洞、重复打转。[The Curious Case of Neural Text Degeneration](https://arxiv.org/abs/1904.09751) 指出，一味追求高概率的解码会产生乏味、异常重复的文本。

于是改为按概率**随机抽样**。但新问题来了：词表很大，尾部有大量概率极小的 token，单个几乎抽不到，加起来却不小。一旦抽中一个离谱的词，后面的内容会顺着它跑偏。

## 怎么工作

### Temperature（温度）

softmax 之前把 logit 除以温度 `T`：

`p_i = exp(z_i / T) / Σ exp(z_j / T)`

`T < 1` 让分布更尖，强者更强；`T > 1` 更平，冷门词机会变大；`T → 0` 趋近贪心。它**不改变排序**，只改变差距。

### 截断尾部

- **top-k**：只在概率最高的 k 个里抽。k 固定，不管分布是尖是平。
- **top-p**（nucleus sampling，核采样，由上面那篇论文提出）：按概率从高到低取，累计达到 p 为止。模型很确定时只留一两个，不确定时自动多留。

```python
import math, random
from collections import Counter

logits = {"周末": 3.0, "本周": 2.0, "假日": 1.0, "量子": -1.0}

def probs(t):
    e = {k: math.exp(v / t) for k, v in logits.items()}
    s = sum(e.values())
    return {k: v / s for k, v in e.items()}

def top_p(p, limit):
    kept, total = {}, 0.0
    for k, v in sorted(p.items(), key=lambda kv: -kv[1]):
        kept[k] = v; total += v
        if total >= limit:
            break
    return {k: v / total for k, v in kept.items()}

for t in (0.5, 1.0, 2.0):
    print(t, {k: round(v, 3) for k, v in probs(t).items()})
print("top-p 0.9:", {k: round(v, 3) for k, v in top_p(probs(1.0), 0.9).items()})
rng = random.Random(0)
p = probs(1.0)
print(Counter(rng.choices(list(p), weights=list(p.values()), k=1000)))
```

实测输出：

```text
0.5 {'周末': 0.867, '本周': 0.117, '假日': 0.016, '量子': 0.0}
1.0 {'周末': 0.657, '本周': 0.242, '假日': 0.089, '量子': 0.012}
2.0 {'周末': 0.474, '本周': 0.287, '假日': 0.174, '量子': 0.064}
top-p 0.9: {'周末': 0.665, '本周': 0.245, '假日': 0.09}
Counter({'周末': 658, '本周': 237, '假日': 97, '量子': 8})
```

温度 1 时“量子”看似只有 1.2%，但一篇回答有几百步，几百次里总会中几次。top-p 0.9 把它去掉了。

### 走一遍两种配置

回到开头的两个功能。起标题：温度调高一些，让分布变平，再用 top-p 砍掉离谱的尾部，一次请求多个候选，让用户挑。抽发票金额：温度调低，让模型几乎总选第一名。

但注意抽金额时“第一名”可能本来就不稳：票面上同时有“小计”和“合计”，两个数字的概率接近。这时低温度只是固定选了稍高的那个。要解决它得改输入，比如写清“取含税合计”，或让模型同时返回它依据的原文片段供程序核对。

想利用随机性提高可靠性时，可以同一题采样几次取多数（通常叫 self-consistency）。代价是费用和延迟按次数增加，而且几次犯同一个错时投票帮不上忙。

### 停止原因

生成会因为模型自己结束、撞到长度上限、遇到指定的停止串、要调用工具等原因停下。API 通常返回一个 stop reason 字段。**解析输出之前先检查它**：撞上限的 JSON 是半截的。

### 温度 0 就确定了吗

不保证。Claude 官方文档写明：[即使温度设为 0，结果也不完全确定，相同输入在不同调用间可能不同](https://platform.claude.com/docs/en/resources/glossary)。服务端的并行浮点运算、与别的请求拼成[批次](inference-serving.md)、模型或基础设施更新都是可能的原因（这几条机理是通用解释，不是对某家服务的确认）。第一步选错一个近似打平的 token，后面全部分叉。

所以测试不要断言整段文本相等，断言结构、字段值和性质，见[评测与回归](llm-evaluation.md)。

## 取舍

| 场景 | 倾向 | 代价 |
|---|---|---|
| 抽取、分类、生成代码或工具参数 | 低温度 | 多次采样几乎相同，想投票时没差异 |
| 头脑风暴、多个候选 | 较高温度 | 偶尔跑题，需要筛选 |

低温度让答案**更一致**，不让它**更正确**。模型坚信的错误会稳定地重复。

不同模型和 API 支持哪些采样参数并不一样，有的会限制或忽略，用前查当前文档。

## 工业应用

- **Claude**：术语表解释了 [temperature 的作用和非确定性](https://platform.claude.com/docs/en/resources/glossary)。
- **约束解码**：在选 token 之前把不合语法的候选概率清零，就能保证输出符合某个格式，见[结构化输出](structured-output.md)。
- 这也解释了为什么 [agent loop](agent-loop.md) 要处理“同样的任务这次走了另一条路”。

## 理解检查

1. temperature 和 top-p 分别改了什么？
   答：temperature 改变概率之间的差距，不改排序；top-p 砍掉尾部候选后重新归一化。
2. 上面的分布在温度 2.0 时用 top-p 0.9，“量子”会留下吗？
   答：前三个累计 0.474+0.287+0.174=0.935，已超过 0.9，所以仍被去掉。
3. 同事的单元测试写着 `assert reply == "退款将在 5 天内到账"`，温度 0，偶尔失败。怎么改？
   答：让模型输出结构化字段（如 `days: 5`）并断言字段；不依赖逐字一致。
4. 换场景：返回的 JSON 偶尔解析失败，总是缺最后的括号。先查什么？
   答：查 stop reason。很可能撞到了最大输出长度，应调大上限或缩小要求的内容，而不是调温度。

## 练习

给上面的代码加 `top_k`，对每种设置抽 10,000 次，统计抽中“量子”的次数。完成标准：固定随机种子结果可复现，并能用概率解释每个次数。
