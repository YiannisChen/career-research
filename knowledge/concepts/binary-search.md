---
slug: binary-search
title: Binary Search
zh: 二分查找
kind: lesson
short: 在单调的范围里每次排除一半，约 20 步就能在一百万个候选中定位
importance: core
difficulty: 2
depth: L3
depth_why: 能用固定的区间定义写对边界，能认出“对答案二分”
prerequisites: [complexity-analysis]
related: [binary-search-tree, two-pointers-sliding-window]
capabilities: [CAP-01]
refs: [RES-GEN-02]
sources:
  - https://github.com/python/cpython/blob/main/Doc/library/bisect.rst
  - https://github.com/git/git/blob/master/Documentation/git-bisect.adoc
checked: 2026-12-27
---

## 是什么

在**有序**（更一般地说：单调）的候选范围里，每次看中间那个，据此扔掉一半。

## 为什么需要

日志文件里有 100 万条按时间排序的记录，要找第一条时间不早于 `10:00` 的。

## 最简单的办法

从头往后看，直到时间达到 10:00。最坏看 100 万条。

## 它哪里不够

它没有利用“已经排好序”。看一眼第 50 万条：如果它早于 10:00，前面 50 万条全都早于 10:00，一次排除一半。重复下去，2²⁰ ≈ 105 万，约 20 步。

## 怎么工作

思路简单，出错几乎都在边界：`<` 还是 `<=`，`mid` 要不要加一。办法是**先定义清楚区间含义，再让每一行服从它**。

推荐左闭右开 `[lo, hi)`，目标是“第一个 ≥ target 的位置”（叫 **lower bound**）。始终保持：

- `lo` 左边的元素都 `< target`；
- `hi` 及右边的元素都 `>= target`；
- `[lo, hi)` 里还没看过。

```python
def lower_bound(a, target):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < target:
            lo = mid + 1        # mid 及左边都太小
        else:
            hi = mid            # mid 可能就是答案，留在右侧区域
    return lo

a = [1, 3, 3, 3, 7, 9]
print(lower_bound(a, 3), lower_bound(a, 4), lower_bound(a, 100))
print(lower_bound(a, 4) - lower_bound(a, 3))   # 3 出现了几次
```

输出 `1 4 6` 和 `3`。循环结束时 `lo == hi`，未看区域为空，`lo` 就是分界点。每一步区间严格缩小，所以不会死循环。目标是否存在要另外检查 `lo < len(a) and a[lo] == target`。

标准库的 `bisect_left` 做的就是这件事（[文档](https://github.com/python/cpython/blob/main/Doc/library/bisect.rst)）。C、Java 里 `(lo + hi)` 可能整数溢出，要写 `lo + (hi - lo) / 2`；Python 整数不会溢出。

### 对答案二分

二分不一定要有数组，只要求一个判断函数呈“假假假真真真”。

题目：一批包裹按顺序装船，要在 D 天内运完，船的最小载重是多少？直接算很难，但**给定载重，判断能否在 D 天内运完**很容易，而且载重越大越容易成功，这就是单调。

```python
def days_needed(weights, cap):
    days, load = 1, 0
    for w in weights:
        if load + w > cap:
            days, load = days + 1, 0
        load += w
    return days

def min_capacity(weights, d):
    lo, hi = max(weights), sum(weights)
    while lo < hi:
        mid = (lo + hi) // 2
        if days_needed(weights, mid) <= d:
            hi = mid
        else:
            lo = mid + 1
    return lo

print(min_capacity([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5))
```

输出 `15`。复杂度是 O(n log(总重量))。题面出现“最小的最大值”“至少多少才能……”时，先问一句：判断某个答案可不可行，是不是容易且单调？

### 手算一次

在 `[1, 3, 3, 3, 7, 9]` 里找第一个 ≥ 4 的位置：

| 轮次 | lo | hi | mid | a[mid] | 动作 |
|---|---|---|---|---|---|
| 1 | 0 | 6 | 3 | 3 | 小于 4，lo = 4 |
| 2 | 4 | 6 | 5 | 9 | 不小于 4，hi = 5 |
| 3 | 4 | 5 | 4 | 7 | 不小于 4，hi = 4 |

`lo == hi == 4`，结束，`a[4] = 7` 就是第一个 ≥ 4 的元素。

死循环几乎总来自区间没有缩小：例如闭区间写法里写了 `lo = mid`，当 `hi = lo + 1` 时 `mid` 恰好等于 `lo`，状态原地不动。左闭右开配 `lo = mid + 1`、`hi = mid` 不会出现这种情况，建议固定只用一种。

## 取舍

| 要求 | 不满足时 |
|---|---|
| 单调性 | 二分会给出错误答案而不报错 |
| 能直接跳到中间 | 链表上无法高效二分 |
| 数据基本静态 | 频繁插入时维护有序数组要 O(n)，改用[二叉搜索树](binary-search-tree.md) |

只查一次的无序数据，排序 O(n log n) 比直接扫 O(n) 更贵。

## 工业应用

- **git bisect**：已知旧提交正常、新提交有 bug，在提交历史上二分找出引入问题的那一次（[文档](https://github.com/git/git/blob/master/Documentation/git-bisect.adoc)）。1,000 个提交约测 10 次。
- [B+ 树](b-plus-tree.md)在每个页内也用二分定位。
- 排查问题时对配置项、数据批次对半切，是同一个方法，见[调试方法](python-debugging.md)。

## 理解检查

1. 把 `hi = mid` 写成 `hi = mid - 1` 会怎样？
   答：mid 可能正是第一个满足条件的位置，被丢掉后返回错误下标。
2. 怎么求最后一个 ≤ target 的位置？
   答：找第一个 > target 的位置再减一；结果为 −1 表示不存在。
3. 旋转过的有序数组 `[7,9,1,3,5]` 找最小值，判断条件是什么？
   答：`a[mid] > a[hi]` 说明最小值在右半边，否则在 mid 或左边（用闭区间）。假设无重复元素。
4. 迁移：一个接口在并发超过某个值后开始超时，怎样找到这个值？
   答：若超时随并发单调出现，就对并发数二分做压测。结果有噪声，每个点要多测几次。

## 练习

不看上文写出 `lower_bound` 和 `upper_bound`，用随机数组对照 `bisect` 测 1,000 组。完成标准：全部一致，且能对每一行说出它维护了哪条不变式。

## 深入：代表题目与工程应用

| 题目 | 类型 |
|---|---|
| Guess Number Higher or Lower、Search Insert Position | 基本边界 |
| Successful Pairs of Spells and Potions | 排序后对每个元素找分界 |
| Find Peak Element | 不要求整体有序，只要能判断往哪边走 |
| Koko Eating Bananas | 对答案二分 |
| Search in Rotated Sorted Array | 先判断哪一半有序 |

工程上：在按时间排序的日志或索引文件里定位起点；用版本二分定位回归（git bisect）；对单机可承受的并发或批大小二分压测。
