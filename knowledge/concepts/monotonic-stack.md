---
slug: monotonic-stack
title: Monotonic Stack and Monotonic Queue
zh: 单调栈与单调队列
kind: lesson
short: 把永远不可能再成为答案的元素丢掉，让剩下的自然有序
importance: core
difficulty: 2
depth: L3
depth_why: 能认出“下一个更大”和“窗口最值”，说清为什么弹掉的元素不会再用到
prerequisites: [stack-and-queue]
related: [two-pointers-sliding-window, heap]
capabilities: [CAP-01]
refs: []
sources:
  - https://github.com/torvalds/linux/blob/master/lib/win_minmax.c
  - https://github.com/python/cpython/blob/main/Doc/library/collections.rst
checked: 2026-12-27
---

## 是什么

内容始终保持递增或递减的[栈](stack-and-queue.md)。两端都要删除时用双端队列，叫**单调队列（monotonic queue）**。它不是新的数据结构，而是一种使用纪律：放入新元素前，先弹掉破坏单调性的旧元素。

## 为什么需要

给 10 万天的价格，求每一天要等几天才出现更高价。

## 最简单的办法

对每一天向后扫，直到遇到更高的价格。

## 它哪里不够

价格一路下跌时每次都扫到末尾，O(n²)。其实很多比较可以省掉：从左到右读，还没等到更高价的那些天，价格从早到晚一定不上升（否则早的那天已经等到了）。

## 怎么工作

### 下一个更大

把“还在等”的下标放进栈。新价格来了，从栈顶把所有比它低的日子结算掉。栈顶是最低的，一旦栈顶不比新价格低，下面的更不会低，可以停。

```python
def wait_days(prices):
    ans, stack = [0] * len(prices), []     # 栈里放下标
    for i, p in enumerate(prices):
        while stack and prices[stack[-1]] < p:
            j = stack.pop()
            ans[j] = i - j
        stack.append(i)
    return ans

print(wait_days([73, 74, 75, 71, 69, 72, 76, 73]))
assert wait_days([]) == [] and wait_days([5, 5, 5]) == [0, 0, 0]
```

输出 `[1, 1, 4, 2, 1, 1, 0, 0]`。虽然有嵌套的 `while`，每个下标最多进栈一次、出栈一次，总共 O(n)。

读前三步：73 进栈；74 更高，弹出 73（等 1 天）；75 弹出 74。栈里放**下标**而不是值，因为答案要算距离。

四种变体只改两处：找更小，把比较反过来；找左边的，在弹完之后看栈顶。“严格更大”还是“大于等于”决定相等元素弹不弹，写之前先确认。

### 柱状图里最大的矩形

每根柱子能向两边扩展到第一根比它矮的为止。维护递增栈：当前柱子更矮时，栈顶的右边界确定了，弹出后新的栈顶就是左边界。

```python
def largest_rect(h):
    stack, best = [], 0
    for i, x in enumerate(h + [0]):        # 末尾补 0，逼出全部结算
        while stack and h[stack[-1]] >= x:
            height = h[stack.pop()]
            left = stack[-1] if stack else -1
            best = max(best, height * (i - left - 1))
        stack.append(i)
    return best

assert largest_rect([2, 1, 5, 6, 2, 3]) == 10
assert largest_rect([]) == 0 and largest_rect([3, 3]) == 6
```

### 单调队列：滑动窗口最大值

窗口每次右移一格，问窗口内最大值。最大值可能过期离开窗口，所以还要从头部删除，栈不够，用 `deque`。

```python
from collections import deque

def window_max(a, k):
    q, out = deque(), []
    for i, x in enumerate(a):
        while q and a[q[-1]] <= x:     # 更旧且不更大，永远赢不了
            q.pop()
        q.append(i)
        if q[0] <= i - k:              # 队头过期
            q.popleft()
        if i >= k - 1:
            out.append(a[q[0]])
    return out

print(window_max([1, 3, -1, -3, 5, 3, 6, 7], 3))
assert window_max([4], 1) == [4]
```

输出 `[3, 3, 5, 5, 6, 7]`。队头永远是当前最大值，总代价 O(n)。

## 取舍

| 求窗口最大值 | 单次代价 | 备注 |
|---|---|---|
| 每个窗口重扫 | O(k) | 最简单 |
| [堆](heap.md)加惰性删除 | O(log n) | 支持更一般的取最值 |
| 单调队列 | 均摊 O(1) | 要求元素按进入顺序过期 |

单调性只服务于事先确定的那一种问题：为最大值丢掉的元素，以后想问第二大就找不回来了。

## 工业应用

- Linux 内核的 [`lib/win_minmax.c`](https://github.com/torvalds/linux/blob/master/lib/win_minmax.c) 跟踪时间窗口内的最小或最大值（注释举的例子是过去五分钟的最小 RTT）。它采用只用常数空间的**近似**算法，注释称结果几乎总与保存整个窗口的实现一致。它和单调队列思路相近，但不是同一个算法。
- Python 的 `deque` 两端操作高效（[文档](https://github.com/python/cpython/blob/main/Doc/library/collections.rst)）。

## 理解检查

1. 两层循环为什么不是 O(n²)？
   答：`while` 每执行一次就弹出一个元素，全程最多弹 n 次。
2. 单调队列里为什么可以丢掉比新元素小的旧元素？
   答：它更早过期，值又不更大，在它存活期间新元素一直都在，它不可能是最大值。
3. 求“每个元素左边第一个更小的元素”，什么时候读答案？
   答：处理当前元素时，弹掉所有大于等于它的之后，栈顶就是答案。
4. 迁移：监控要显示最近 60 秒的最大延迟，每秒一个样本。
   答：单调递减队列，存时间和值；新样本弹掉队尾不大于它的，过期的从队头移除。

## 练习

从空白写“下一个更大元素（环形数组）”。提示：下标走两圈，用 `i % n`。完成标准：空数组、全部相等、严格递减三种输入正确，并与暴力版本在随机短数组上一致。

## 深入：代表题目与工程应用

| 题目 | 类型 |
|---|---|
| Daily Temperatures | 下一个更大 |
| Online Stock Span | 左边连续不大于今天的天数，在线处理 |
| Largest Rectangle in Histogram | 两侧第一个更矮 |
| Trapping Rain Water | 栈或双指针 |
| Sliding Window Maximum | 单调队列 |
| Car Fleet | 排序后用栈合并 |
