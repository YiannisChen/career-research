---
slug: prefix-sum
title: Prefix Sum
zh: 前缀和
kind: lesson
short: 预先累加一次，任意一段连续区间的和就变成两个数相减
importance: core
difficulty: 2
depth: L3
depth_why: 能写对下标，能用前缀和加哈希表数子数组，知道数据会修改时要换结构
prerequisites: [array-and-linked-list, hash-table]
related: [two-pointers-sliding-window, dynamic-programming]
capabilities: [CAP-01]
refs: [RES-GEN-02]
sources:
  - https://prometheus.io/docs/concepts/metric_types/
  - https://github.com/python/cpython/blob/main/Doc/library/itertools.rst
checked: 2026-12-27
---

## 是什么

**前缀和（prefix sum）**：`p[i]` 表示数组前 i 个元素之和，`p[0] = 0`。那么下标 `[l, r)`（含 l 不含 r）的和就是 `p[r] - p[l]`。

## 为什么需要

一家店记录了 100,000 天的销售额，报表系统要回答 100,000 次“第 l 天到第 r 天一共卖了多少”。

## 最简单的办法

每次查询把那一段加一遍。

## 它哪里不够

单次最多加 10 万个数，10 万次查询约 10¹⁰ 次加法的量级。浪费在重复：查 `[0, 50000)` 和 `[0, 50001)` 时，前 5 万个数加了两遍。

## 怎么工作

### 一维

预处理一次 O(n)，之后每次查询 O(1)。

```python
from itertools import accumulate

def build(a):
    return list(accumulate(a, initial=0))

def range_sum(p, l, r):          # a[l:r] 的和
    return p[r] - p[l]

a = [3, 1, -4, 1, 5]
p = build(a)
print(p)
assert range_sum(p, 1, 4) == sum(a[1:4]) == -2
assert range_sum(p, 2, 2) == 0 and build([]) == [0]
```

输出 `[0, 3, 4, 0, 1, 6]`。多放一个 `p[0] = 0`，是为了让“从开头算起”的区间不用特判。

### 反过来问：有多少段的和等于 k

区间和等于 k，即 `p[r] - p[l] = k`，也就是 `p[l] = p[r] - k`。从左到右扫，用[哈希表](hash-table.md)记每个前缀值出现过几次，当前位置直接查。

```python
def count_sum_k(a, k):
    seen, prefix, count = {0: 1}, 0, 0
    for x in a:
        prefix += x
        count += seen.get(prefix - k, 0)   # 以当前位置结尾的子数组个数
        seen[prefix] = seen.get(prefix, 0) + 1
    return count

assert count_sum_k([1, -1, 1, 1], 2) == 2
assert count_sum_k([], 0) == 0
assert count_sum_k([0, 0], 0) == 3
print(count_sum_k([1, -1, 1, 1], 2))
```

输出 `2`。两个容易错的地方：`{0: 1}` 代表空前缀，漏掉它就数不到从开头开始的段；必须**先查再存**，否则 k = 0 时会把长度为 0 的段算进去。这个办法不要求元素非负，这正是[滑动窗口](two-pointers-sliding-window.md)做不到的。

同一个框架换掉“记什么”：和能被 k 整除，记 `prefix % k`；要最长的段，记每个值**第一次**出现的下标。

### 二维

矩阵里反复求子矩形的和。令 `P[i][j]` 为左上 i 行 j 列的总和，用“加上、加左、减去重叠的左上角”：

```python
def build2d(g):
    R, C = len(g), len(g[0])
    P = [[0] * (C + 1) for _ in range(R + 1)]
    for i in range(R):
        for j in range(C):
            P[i + 1][j + 1] = g[i][j] + P[i][j + 1] + P[i + 1][j] - P[i][j]
    return P

def rect(P, r1, c1, r2, c2):      # 半开区间 [r1,r2) × [c1,c2)
    return P[r2][c2] - P[r1][c2] - P[r2][c1] + P[r1][c1]

g = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
P = build2d(g)
assert rect(P, 1, 1, 3, 3) == 5 + 6 + 8 + 9
assert rect(P, 0, 0, 3, 3) == 45
```

### 差分：区间修改，最后读取

对称的问题：很多次“给 `[l, r)` 每个数加 v”，最后才看结果。只在两端打记号 `d[l] += v`、`d[r] -= v`，最后对 d 做一次前缀和。

```python
from itertools import accumulate

def apply(n, updates):
    d = [0] * (n + 1)
    for l, r, v in updates:
        d[l] += v
        d[r] -= v
    return list(accumulate(d[:n]))

assert apply(5, [(1, 3, 10), (2, 5, 1)]) == [0, 10, 11, 1, 1]
```

## 取舍

| 场景 | 选择 |
|---|---|
| 数据不变，查询很多 | 前缀和 |
| 修改很多，最后一次读出 | 差分数组 |
| 修改和查询交替 | 树状数组（Fenwick tree）或线段树，两种操作都是 O(log n) |
| 最大值、最小值 | 减法不能撤销最值，不适用；见[单调栈](monotonic-stack.md)里的单调队列 |

付出的是 O(n) 额外空间。浮点数大量累加再相减会积累舍入误差；定长整数语言要注意累加值溢出。

## 工业应用

- Prometheus 的 counter 是只增（重启时归零）的累积值，一段时间内的增量靠两个时刻的值相减得到；经典 histogram 的桶也是累积的，每个桶统计小于等于上界的全部观测（[文档](https://prometheus.io/docs/concepts/metric_types/)）。这和前缀和是同一个想法，另外要处理归零。见[可观测性](observability.md)。
- Python 的 `itertools.accumulate` 直接生成累积序列（[文档](https://github.com/python/cpython/blob/main/Doc/library/itertools.rst)）。

## 理解检查

1. 为什么 `p` 的长度是 n + 1？
   答：要表示“空前缀”，使从下标 0 开始的区间同样用 `p[r] - p[l]`。
2. 数组全是非负数，求和恰好为 k 的子数组个数，前缀和加哈希表还对吗？
   答：对。滑动窗口也能做，但有 0 时计数要小心。
3. 二维查询公式里为什么最后要加回 `P[r1][c1]`？
   答：减掉上方和左方时，左上角那块被减了两次。
4. 迁移：统计每个时刻同时在线的人数，输入是每人的上线、下线分钟。
   答：差分数组：上线处 +1，下线处 −1，再做前缀和。

## 练习

从空白实现“和为 k 的最长子数组长度”（元素可负）。完成标准：通过空数组（0）、整段恰好为 k、没有任何一段（0）、k = 0 且含多个 0 这些用例，并与双重循环版本在随机短数组上一致。

## 深入：代表题目与工程应用

| 题目 | 考什么 |
|---|---|
| Find the Highest Altitude、Find Pivot Index | 最基本的累加；右侧和 = 总和 − 左侧和 − 当前值 |
| Product of Array Except Self | 前缀积和后缀积，不用除法 |
| Subarray Sum Equals K | 哈希表计数 |
| Contiguous Array | 把 0 当 −1，找最长和为 0 的段 |
| Range Sum Query 2D - Immutable | 二维前缀和 |
| Corporate Flight Bookings | 差分 |
