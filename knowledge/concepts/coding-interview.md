---
slug: coding-interview
title: Coding Interview
zh: 编码面试怎么进行
kind: guide
short: 限时解一个小问题，面试官同时看沟通、解题、代码和测试，不只看最后能否通过
importance: core
difficulty: 2
depth: L3
depth_why: 能在限时、有人看着的条件下完成澄清、方案、编码、手动测试和复杂度分析
prerequisites: [complexity-analysis]
related: [explaining-in-english, hash-table, two-pointers-sliding-window, python-testing]
capabilities: [CAP-01, CAP-03]
refs: [RES-GEN-01]
sources:
  - https://www.techinterviewhandbook.org/coding-interview-rubrics/
  - https://www.techinterviewhandbook.org/coding-interview-prep/
checked: 2026-12-27
---

## 沉默 30 分钟后交出正确代码

面试官给一道题，你低头写，30 分钟后代码跑通。仍可能评得一般：对方不知道你考虑过什么、为什么这样选、发现 bug 靠的是推理还是运气。

面试是在很短的时间里模拟“和你一起解决问题”。[Tech Interview Handbook 的评分维度整理](https://www.techinterviewhandbook.org/coding-interview-rubrics/)分成四项：

| 维度 | 面试官在看 |
|---|---|
| Communication | 是否先澄清，是否解释思路和取舍，写代码时是否持续交流 |
| Problem solving | 是否系统地分析、优化，复杂度是否说对 |
| Technical competency | 能否把方案变成干净、少错的代码 |
| Testing | 是否自己测典型和边界情况，发现并修 bug |

这是第三方整理的通用框架，各公司实际评分表并不公开一致。

## 流程

```mermaid
flowchart TB
  A["澄清题目"] --> B["举例子"]
  B --> C["说暴力解和复杂度"]
  C --> D["优化，确认后动手"]
  D --> E["写代码"]
  E --> F["手动走测试"]
  F --> G["复杂度和追问"]
```

按 45 分钟的场次，一个可参考的分配是：澄清与方案约 10 分钟，编码约 20 分钟，测试与追问约 10 分钟。这只是练习用的节奏，不是规则。

## 走一遍

题目（自编）：给一串请求的用户 id，返回**第一个只出现过一次**的 id。

**澄清。** 问会改变代码的问题：输入可能为空吗？没有这样的 id 返回什么？数据能全部放进内存吗？是一次性给数组，还是不断到来的流？假设得到：数组，可能为空，返回 `None`。

**例子。** `["a", "b", "a", "c"]` 应返回 `"b"`。再想边界：`[]`、`["a", "a"]`。

**暴力解。** 对每个元素数一遍全数组，O(n²)。说出来但不必写。它保证你有一个正确的起点。

**优化。** 重复的工作是反复计数，用[哈希表](hash-table.md)先数一遍，再按原顺序找第一个计数为 1 的。时间 O(n)，额外空间 O(k)，k 是不同 id 的数量。问一句：“这个方向可以的话我开始写。”

```python
from collections import Counter

def first_unique(ids):
    counts = Counter(ids)
    for x in ids:
        if counts[x] == 1:
            return x
    return None

assert first_unique(["a", "b", "a", "c"]) == "b"
assert first_unique([]) is None
assert first_unique(["a", "a"]) is None
print("pass")
```

输出 `pass`。

**测试。** 面试里常常不能运行。拿一个小例子逐行走，写出变量的值：`counts = {a:2, b:1, c:1}`，遍历到 `a` 跳过，到 `b` 返回。不要只说“看起来对”。

**追问。** 常见形式是改需求，例如“id 不断到来，随时查询当前第一个唯一的”。每次重扫太慢，可以维护计数和一个有序的候选队列，查询时从队头丢掉已经重复的。这类“写小类再逐步加需求”的题也很常见，练法见 [LRU Cache 设计](lru-cache.md)和[类与 dataclass](python-classes.md)。仓库的[招聘策略](../../docs/05-recruiting-strategy.md)列出了已看到的各环节形式。

追问的版本可以这样写。用一个字典记次数，一个队列按到达顺序存候选；每个 id 最多进队、出队各一次，所以每次操作均摊 O(1)：

```python
from collections import deque

class FirstUnique:
    def __init__(self):
        self.count, self.queue = {}, deque()

    def add(self, x):
        self.count[x] = self.count.get(x, 0) + 1
        if self.count[x] == 1:
            self.queue.append(x)

    def current(self):
        while self.queue and self.count[self.queue[0]] > 1:
            self.queue.popleft()          # 已经重复，永远不会再唯一
        return self.queue[0] if self.queue else None

s, seen = FirstUnique(), []
for x in ["a", "b", "a", "c", "b"]:
    s.add(x)
    seen.append(s.current())
print(seen)
```

输出 `['a', 'a', 'b', 'b', 'c']`。写的时候要讲出那句关键理由：“一旦重复就不可能再变回唯一，所以可以永久丢掉。”这句话比代码更能说明你懂了。被问到代价时接着答：计数字典随不同 id 数增长，长时间运行的流需要淘汰策略或只统计一个时间窗口。

## 卡住时

不要沉默。按顺序试：

1. 手算一个小例子，说出你是怎么算的；
2. 说出暴力解，问自己哪一步在重复计算；
3. 换结构想：排序、哈希、[双指针](two-pointers-sliding-window.md)、[堆](heap.md)、[二分](binary-search.md)；
4. 给一个简化版（输入已排序、只有一种字符）的解；
5. 明说卡在哪里，接住提示。接受提示后快速推进，比假装没听到好得多。

## 在线测评和 AI

OA（Online Assessment，在线测评）通常没有人看着，按通过的测试计分：先读完所有题，先拿确定的分，注意输入规模决定允许的复杂度。是否允许 AI、是否允许查资料，以该场的说明为准；没写明就问。有些流程会专门考在陌生代码里调试或检查 AI 生成的代码，方法见[怎样读一个大代码库](reading-codebases.md)。

## 怎么练

刷过的题记不住，多半是因为看完答案就算过。有效的做法是限时独立做，不通过的隔几天从空白重写，记录卡在哪一步（没想到结构？边界错？说不清？）。备考安排见 [Handbook 的准备指南](https://www.techinterviewhandbook.org/coding-interview-prep/)。开口讲的部分见[英文边写边讲](explaining-in-english.md)。

复盘时给自己按四个维度各写一句具体观察，不打笼统的分。例如“没问空输入就开始写”“边界靠面试官提醒”。下一次练习只挑其中一项改。

## 理解检查

1. 为什么已经知道最优解，仍建议先提一句暴力解？
   答：花几十秒确认理解了题意，给出正确性基线，也展示优化是怎样推出来的。不需要实现它。
2. 哪个澄清问题最值得问？
   答：答案会改变代码或数据结构选择的问题，如输入规模、是否有序、空输入和重复值、流式还是一次性。
3. 换场景：数据大到内存放不下，上面的题怎么办？
   答：例如按 id 哈希分到多个文件，每个文件单独计数并记录首次出现位置，再取位置最小的唯一 id。

## 练习

找一道没做过的中等难度题，录音限时完成。回听检查：澄清了几个问题、超过一分钟的沉默有几次、是否自己发现过 bug、复杂度是否说对。四项都有记录才算一次完整练习。
