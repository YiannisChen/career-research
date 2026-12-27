---
slug: ai-assisted-engineering
title: AI-assisted Engineering
zh: AI 辅助编程下的验证与独立实现
kind: lesson
short: 用 AI 写代码时，仍由自己先定义“怎样算对”、预测行为、构造反例，并分清哪些成果能证明自己的能力
importance: core
difficulty: 2
depth: L4
depth_why: 能在不看实现的情况下写出能抓住错误的测试，对 AI 写的代码找出并复现缺陷，并能不借助 AI 重新实现核心部分
prerequisites: [python-testing]
related: [python-debugging, testing-strategy, git-code-review, reading-codebases]
capabilities: [CAP-04, CAP-02]
refs: []
sources:
  - https://genai.owasp.org/llmrisk/llm052025-improper-output-handling/
checked: 2026-12-27
---

## 是什么

AI 辅助编程时有两件事要分开：

1. **这段代码对不对**：需要独立于生成者的验证。
2. **我会不会写、会不会查**：需要在没有帮助时做出来的证据。

代码跑通只部分回答了第一件，对第二件几乎什么都没说。

## 为什么需要

你让 AI 写一个切块函数给 [RAG](rag.md) 用：把词列表切成每块 `size` 个、相邻块重叠 `overlap` 个。它给出三行代码，你用 10 个词试了一下，输出正确，合并。之后有人把配置改成 `size=200, overlap=300`，整个知识库索引变成空的，没有任何报错。

读起来合理不等于正确。生成的代码通常语法对、命名好、常见输入能过，问题藏在你没想到要试的地方。

## 最简单的办法

让 AI 写代码，自己读一遍，跑一个典型例子。

## 它哪里不够

- 读代码时很容易顺着作者的思路走，看到的是“它想做什么”。
- 典型例子（happy path）恰好是实现时最不会错的那条路。
- 让同一个模型写测试，测试和实现可能带着同一个误解（我推断）。
- 能看懂解法和能从空白写出来是两种能力，读的时候很难感觉到差别。

## 怎么工作

```mermaid
flowchart TB
  S["写下契约与反例"] --> P["读代码, 先预测输出"]
  P --> R["运行, 对比预测"]
  R -->|不一致| D["缩小成最小复现"]
  R -->|一致| E["边界与不变量检查"]
  E -->|失败| D
  D --> F["修复, 留下回归测试"]
```

### 1. 先写契约和测试

在看实现**之前**写下：输入范围、非法输入怎么办、无论什么输入都成立的性质（**不变量**）。对切块函数：

- 每个元素至少出现在一块里，顺序不变；
- 每块非空且不超过 `size`；
- 相邻块重叠 `overlap` 个；
- 不产生完全包含在前一块里的多余块；
- `size <= 0`、`overlap < 0`、`overlap >= size` 要报错。

### 2. 先预测，再运行

运行前写下具体预测：“10 个元素、size 4、overlap 2，应得 4 块，最后一块是 6–9。” 预测错了，说明你对代码的理解有缺口，或代码有 bug；两种都值得查。先看输出再解释，什么输出都能解释通。

### 3. 快乐路径通过，边界失败

```python
def chunk_ai(items, size, overlap):          # 看上去很合理的实现
    step = size - overlap
    return [items[i:i + size] for i in range(0, len(items), step)]

# 常见的那个例子：通过
assert chunk_ai(list(range(10)), 4, 0) == [[0, 1, 2, 3], [4, 5, 6, 7], [8, 9]]

# 同一个实现的另外三种输入
print(chunk_ai(list(range(10)), 4, 2)[-2:])  # 最后一块是多余的
print(chunk_ai(list(range(10)), 4, 6))       # 数据静默消失
try:
    chunk_ai(list(range(10)), 4, 4)
except ValueError as e:
    print("ValueError:", e)                  # 报错信息和原因对不上

def chunk(items, size, overlap):
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("need size > 0 and 0 <= overlap < size")
    out, start = [], 0
    while start < len(items):
        out.append(items[start:start + size])
        if start + size >= len(items):       # 已经到尾部
            break
        start += size - overlap
    return out

def check(f):                                # 用不变量穷举小输入
    for n in range(8):
        for size in range(1, 5):
            for ov in range(size):
                data = list(range(n))
                got = f(data, size, ov)
                rebuilt = got[0] + [x for c in got[1:] for x in c[ov:]] if got else []
                if rebuilt != data or any(not c or len(c) > size for c in got):
                    return (n, size, ov)
                if len(got) > 1 and len(got[-1]) <= ov:
                    return (n, size, ov)
    return None

print("AI 版第一个反例 (n, size, overlap):", check(chunk_ai))
assert check(chunk) is None
for bad in (4, 6, -1):
    try:
        chunk([1], 4, bad)
        raise AssertionError("应当报错")
    except ValueError:
        pass
```

实测输出：

```text
[[6, 7, 8, 9], [8, 9]]
[]
ValueError: range() arg 3 must not be zero
AI 版第一个反例 (n, size, overlap): (2, 2, 1)
```

穷举小输入比手挑例子更有效：反例自动给出，而且已经很小。它仍只覆盖你写出的性质和试过的范围。

### 4. 审查 AI 代码的清单

| 查什么 | 具体问法 |
|---|---|
| 边界 | 空、一个、恰好等于上限、超过上限、重复、负数 |
| 失败路径 | 超时、异常、部分成功时状态是什么；有没有吞掉异常 |
| 副作用 | 重试会不会重复写（见[幂等](idempotency.md)） |
| 并发 | 读后写之间能否被插入 |
| 外部接口 | 函数名、参数、默认值是否真实存在：查官方文档 |
| 安全 | 外部输入是否进了 SQL、shell、路径、HTML；模型输出[也算不可信输入](https://genai.owasp.org/llmrisk/llm052025-improper-output-handling/) |
| 范围 | diff 有没有顺手改了无关行为或删了测试 |

### 5. 出 bug 时先复现

不要把报错贴回去反复“再修一下”。先固定一个会失败的最小用例，写下根因假设，验证后再改（方法见[调试](python-debugging.md)）。可以让 AI 提假设，判断对错的是复现。修完后，回归测试在旧代码上必须失败。

### 6. 哪些帮助会让“独立完成”的证据失效

| 做法 | 能否算独立实现 |
|---|---|
| 查语言和库的官方文档 | 通常能，记下来 |
| 写完、测完之后让 AI 评审 | 之前的版本能；按建议改的部分不能 |
| 让 AI 解释错误信息 | 实现可能能，**定位能力**的证据打折 |
| 问过解法思路、看过答案或代码 | 不能；只能记为“AI 辅助” |
| AI 补全出整段逻辑 | 不能 |
| 刚看完答案马上重写 | 不能；隔几天从空白重做才算数 |

AI 辅助完成的东西仍然有价值，只是标签要诚实。要拿独立证据：关掉补全和对话，从空白文件实现，用事先写好的测试判定，失败处记下原因。

## 取舍

| 做法 | 得到 | 付出 |
|---|---|---|
| 全部交给 AI | 快 | 错误难发现，出问题时不会查 |
| 先写测试和预测，再用 AI | 快，且有验证 | 前期多花功夫 |
| 完全手写 | 练到实现能力 | 慢 |

按目的分配：核心逻辑和正在学的部分自己写；样板代码、格式转换、熟悉的胶水代码交给 AI，但验证标准不降低。一次性脚本可以宽松，会写数据、动钱、给别人用的代码不行。

## 工业应用

- 团队里的把关手段不因代码由谁生成而改变：[代码评审](git-code-review.md)、自动测试和 [CI](ci-cd.md)。提交者要能解释每一处改动。
- 开源项目对 AI 生成内容的要求各不相同，投 PR 前读贡献规则，见[开源贡献](open-source-contribution.md)。
- 是否允许在面试中使用 AI 因场次而异，以说明为准，见[编码面试](coding-interview.md)。
- 产品里让模型生成 SQL、HTML 或命令时，同样要在执行前校验，见 [Prompt Injection](prompt-injection.md)。

## 理解检查

1. 为什么“跑通了我给的例子”证明得很少？
   答：例子多半落在实现最不容易错的路径上；没试的输入没有任何证据。
2. 为什么要先写下预测再运行？
   答：事后解释总能自圆其说；事先的预测能暴露理解缺口。
3. AI 写了实现和 20 个测试，全部通过。还要做什么？
   答：对照自己写的契约看缺什么；故意改坏实现，确认测试会失败；补非法输入和失败路径。
4. 看过 AI 的解法后自己默写出来，能算独立实现吗？
   答：不能。隔一段时间、不看任何参考从空白实现，并能应对一个改动过的需求，才是证据。
5. 换场景：AI 写的下单接口“超时后重试三次”，本地测试通过。先查什么？
   答：超时时请求可能已经成功，重试会重复下单。造一个“写成功但响应丢失”的假下游，检查订单数；需要幂等键。

## 练习

从空白文件完成，过程中不用 AI：

1. 只看下面的需求写测试：`merge(intervals)` 合并闭区间。用例至少覆盖空列表、乱序输入、端点相接 `[1,2],[2,3]`、完全包含、单点 `[5,5]`、起点大于终点（应报错）、不修改传入的列表。
2. 让 AI 写实现（或请别人写）。运行前逐条预测通过还是失败。
3. 写一个穷举或固定种子的随机检查：结果有序、互不相交、覆盖的点与输入一致（整数和半整数点都要查：只查整数点会放过把 `[1,2]`、`[3,4]` 错并成 `[1,4]` 的实现）。
4. 关掉 AI 自己实现一遍。

完成标准：测试能让三个故意写错的版本（把 `<=` 改成 `<`、漏排序、原地修改输入）全部失败；自己的实现一次性通过之前没改过的测试，或记下每次失败的原因。
