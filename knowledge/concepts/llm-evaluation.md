---
slug: llm-evaluation
title: Evaluation
zh: 评测与回归
kind: lesson
short: 用固定的样例集和打分规则衡量模型功能的质量，改提示或换模型时知道变好还是变差
importance: core
difficulty: 2
depth: L4
depth_why: 能独立搭评测集和运行器，选对打分方式，判断差异是否只是噪声，并接进 CI
prerequisites: [structured-output]
related: [agent-evaluation, rag, testing-strategy, ci-cd]
capabilities: [CAP-07, CAP-04]
refs: []
sources:
  - https://platform.claude.com/docs/en/test-and-evaluate/develop-tests
  - https://arxiv.org/abs/2306.05685
  - https://sre.google/workbook/canarying-releases/
checked: 2026-12-27
---

## 是什么

**评测**（evaluation，常简称 eval）：一组输入、每个输入的期望或评分标准、一个打分器，跑一遍得到数字。改动前后各跑一次、比较结果，防止“修好一个、弄坏三个”，就是**回归**评测。

## 为什么需要

邮件分类功能上线了。有人反馈“退款邮件被分成故障”。你在提示里加一句话，手工试这封邮件，对了，合并。一周后发现发票类邮件开始错分。

没有评测，每次修改都是凭几个例子的印象下注。换模型版本时更是无从判断。

## 最简单的办法

改完手工试几条，看着顺眼就行。再进一步：像普通单元测试一样断言输出等于某个字符串。

## 它哪里不够

手工试的样本少且总是那几条。逐字断言又太脆：输出[不保证确定](sampling-decoding.md)，同一个正确意思有很多写法。[传统测试](testing-strategy.md)回答“这段代码对不对”，这里要回答“在一类输入上，**多大比例**是对的”。

## 怎么工作

### 1. 先定义“好”

写成可测量的句子：“分类准确率至少 90%，紧急邮件漏判（判成不紧急）不超过 2%。” 不同错误代价不同，要分开数。只看总准确率会掩盖这一点：如果 95% 的邮件不紧急，永远答“不紧急”也有 95%。

### 2. 建样例集

- 来自真实输入（脱敏后），加上故意构造的边界情况：空内容、两类混合、恶意指令、无答案。
- 每个线上错误修复时，把它加进来。
- 从几十条开始就有用。
- 留一部分**不看**，调提示时只用另一部分，否则提示会对着题目写（过拟合）。

### 3. 选打分方式

能用代码判就不用模型判。

| 方式 | 适合 | 局限 |
|---|---|---|
| 精确匹配、字段比较 | 分类、抽取 | 只适合答案唯一 |
| 代码检查性质 | JSON 合法、引用编号存在、生成的代码通过测试 | 只查可形式化的部分 |
| LLM judge（让模型按标准打分） | 摘要、语气、是否忠于资料 | 有偏差，要校准 |
| 人工 | 定标准、校准其他打分器 | 慢、贵 |

关于 LLM judge：[MT-Bench 研究](https://arxiv.org/abs/2306.05685)发现它和人类偏好能达到很高一致（超过 80%），同时存在**位置偏差**（偏爱某个顺序的答案）、**冗长偏差**和**偏爱自己生成内容**。实践上：评分标准写具体、尽量问是非题、比较两个答案时交换顺序、先拿几十条人工标注检查 judge 与人是否一致。judge 本身也是要评测的模型功能。

### 4. 运行器和比较

```python
import random

cases = [(f"c{i}", "billing" if i % 4 == 0 else "bug" if i % 4 == 1 else "other") for i in range(40)]

def version_a(i, label):      # 模拟旧提示：会漏掉一部分账单类
    return "other" if label == "billing" and i % 8 == 0 else label

def version_b(i, label):      # 模拟新提示：修好账单，但把一些故障类判错
    return "other" if label == "bug" and i % 12 == 1 else label

def run(system):
    return [int(system(int(cid[1:]), label) == label) for cid, label in cases]

a, b = run(version_a), run(version_b)
print("A", sum(a) / len(a), "B", sum(b) / len(b))
print("修好", [c[0] for c, x, y in zip(cases, a, b) if y > x])
print("弄坏", [c[0] for c, x, y in zip(cases, a, b) if x > y])

rng = random.Random(0)
diffs = [y - x for x, y in zip(a, b)]
boot = sorted(sum(rng.choices(diffs, k=len(diffs))) / len(diffs) for _ in range(5000))
print("差值 95% 区间", round(boot[125], 3), "到", round(boot[-126], 3))
```

实测输出：

```text
A 0.875 B 0.9
修好 ['c0', 'c8', 'c16', 'c24', 'c32']
弄坏 ['c1', 'c13', 'c25', 'c37']
差值 95% 区间 -0.125 到 0.175
```

总分从 87.5% 到 90%，看起来更好。但逐条看：修好 5 个，弄坏 4 个，而且弄坏的全是故障类。最后几行是 **bootstrap**（自助法）：从现有题目里有放回地反复抽样，看差值的波动范围。区间横跨 0，说明这点提升在 40 题上**无法和运气区分**。

所以报告要包含：总分、按类别分组的分数、逐条的变化、样本量。输出有随机性时，同一题多跑几次看通过率。同一题的多次运行彼此相关，不能当成独立题目来缩窄区间。

### 5. 接进流程

```mermaid
flowchart TB
  C["改提示、模型或检索"] --> E["跑评测集"]
  E --> G{"关键指标过线?"}
  G -->|否| F["看失败样例"] --> C
  G -->|是| D["发布, 监控线上"]
  D --> N["新错误加入样例集"] --> E
```

在 [CI](ci-cd.md) 里可以每次跑小的快速集，定期跑完整集。同时记录模型版本、提示版本、数据集版本，否则两次分数没法比。

### 多步系统要分段评

[RAG](rag.md) 要分开量检索召回和答案质量。[Agent](agent-evaluation.md) 还要看过程：调了什么工具、有没有越权、花了多少步。

### 线上评测与版本灰度

离线样例集代表不了全部真实流量，改动过了离线门槛后还要分步放量。把模型版本、提示版本、检索配置当成一个**发布单元**：一起版本化、一起回滚，每条请求的记录里都带版本号。

1. **Shadow（影子）**：新版本处理真实输入的副本，结果只记录、不给用户。有副作用的工具必须换成假的。
2. **Canary（灰度）**：一小部分用户用新版本，其余作对照组，[同一时段比较](https://sre.google/workbook/canarying-releases/)。上线前后对比会混进周末、活动等时间因素。
3. **放量或回滚**：事先写好阈值，例如错误率、解析失败率、转人工率、延迟、每任务费用。

分组要稳定：同一用户来回切版本，体验和数据都会乱。

```python
import hashlib

def variant(user_id, experiment, percent):
    h = hashlib.sha256(f"{experiment}:{user_id}".encode()).digest()
    return "new" if int.from_bytes(h[:4], "big") % 100 < percent else "old"

users = [f"u{i}" for i in range(10_000)]
at5 = {u for u in users if variant(u, "prompt-v8", 5) == "new"}
at20 = {u for u in users if variant(u, "prompt-v8", 20) == "new"}
assert at5 <= at20                       # 放量时原来在新版的人不会被换回去
assert 0.04 < len(at5) / len(users) < 0.06
```

线上没有标准答案，可用信号有用户纠正、重试、放弃率，以及抽样让人或 judge 复查。它们是代理指标，可能和质量脱节。小比例灰度样本少，罕见的严重错误很可能一次都不出现，所以安全类用例仍要靠离线集挡住。

## 取舍

| 选择 | 得到 | 付出 |
|---|---|---|
| 更大的样例集 | 能看出更小的差异 | 运行费用和维护 |
| LLM judge | 能评开放式输出 | 偏差和额外成本 |
| 严格门槛挡发布 | 回归进不来 | 噪声会造成误拦 |

公开 benchmark 适合粗选模型，不能代替你自己任务上的评测。

## 工业应用

- **Claude 文档**的[评测指南](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)建议成功标准要具体可测，列出代码、LLM、人工三类打分，建议 LLM 打分时用与生成不同的模型，并提出宁可多一些自动打分的题，也好过很少的人工精评题。
- 离线评测之外，线上还要看用户反馈和抽样复查，见[可观测性](observability.md)。

## 理解检查

1. 为什么总准确率不够？
   答：类别不均和错误代价不同会被平均掉，要按类别和错误类型分开看。
2. 上面的例子里，该不该发布 B？
   答：凭这组数据不能认定更好。故障类出现 4 个新错误，应先看这些样例、修正，再扩充样例集。
3. 用同一个模型生成摘要并打分，有什么风险？
   答：可能偏爱自己的风格。换模型当 judge，并用人工标注校准。
4. 评测分数很高，用户仍抱怨。可能原因？
   答：样例不代表真实输入分布；对着评测集调过头；打分标准漏掉了用户在意的方面。
5. 换场景：给“自然语言生成 SQL”功能设计打分器。
   答：在固定的测试库上执行生成的 SQL 和参考 SQL，比较结果集，而不是比较 SQL 字符串；再加只读、超时等检查。测试数据要能区分似是而非的写法。

## 练习

为任意一个小功能（分类、抽取或问答）做一套评测：至少 30 条带标签样例（分成调试集和保留集）、一个运行器、按类别的分数、两版对比的逐条变化。完成标准：一条命令能跑完；故意改坏提示或假模型时，脚本以非零状态退出并指出哪些题变差。
