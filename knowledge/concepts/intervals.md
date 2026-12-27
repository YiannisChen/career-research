---
slug: intervals
title: Intervals
zh: 区间问题
kind: lesson
short: 把区间按端点排序后扫描，合并、查重叠和数并发量都变成一次遍历
importance: core
difficulty: 2
depth: L3
depth_why: 能先确认端点是否算重叠，能说出该按起点还是终点排序
prerequisites: [complexity-analysis]
related: [greedy, heap, prefix-sum]
capabilities: [CAP-01]
refs: []
sources:
  - https://www.postgresql.org/docs/current/rangetypes.html
checked: 2026-12-27
---

## 是什么

**区间（interval）**是一对起点和终点：会议 9:00–10:00，IP 段，文件里的一段字节。本页约定半开区间 `[start, end)`：包含起点，不含终点，所以 9–10 和 10–11 不重叠。

## 为什么需要

会议室系统里有 10 万条预订，要找出被占用的时间段，并判断需要几间房。

## 最简单的办法

两两比较是否重叠。两个半开区间重叠，当且仅当 `a.start < b.end and b.start < a.end`。

## 它哪里不够

两两比较约 5×10⁹ 次。而且重叠会传递：A 接 B、B 接 C，合并结果要反复迭代。

## 怎么工作

### 按起点排序，合并

排序后，能和当前合并段相连的区间一定紧挨着出现。只要看下一个起点是否超过当前段的终点。

```python
def merge(intervals):
    out = []
    for s, e in sorted(intervals):
        if out and s <= out[-1][1]:            # <=：首尾相接也合并
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out

assert merge([(8, 10), (1, 3), (2, 6)]) == [[1, 6], [8, 10]]
assert merge([(1, 10), (2, 3)]) == [[1, 10]]     # 被包含
assert merge([(1, 2), (2, 3)]) == [[1, 3]]
assert merge([]) == []
```

`max` 不能省，否则被包含的短区间会把终点缩回去。合并时用 `<=`（相接的忙碌时间可以连成一段），判断冲突时用 `<`，两者含义不同，按题意定。

### 最多同时有几个

把每个区间拆成两个事件：起点 +1，终点 −1，按时间扫过去。同一时刻先处理 −1（元组排序时 −1 在 +1 前面），符合半开区间。

```python
def max_overlap(intervals):
    events = sorted([(s, 1) for s, _ in intervals] + [(e, -1) for _, e in intervals])
    cur = best = 0
    for _, d in events:
        cur += d
        best = max(best, cur)
    return best

assert max_overlap([(9, 10), (9, 12), (10, 11)]) == 2
assert max_overlap([]) == 0
print(max_overlap([(1, 5), (2, 6), (3, 7)]))
```

输出 `3`。需要知道分给哪一间时，改用[堆](heap.md)保存各房间的结束时间。

### 最多能选几个互不重叠的

这次按**终点**排序：先结束的给后面留下的空间最多。这是[贪心](greedy.md)的经典例子，证明在那一页。

```python
def max_non_overlapping(intervals):
    end, count = float("-inf"), 0
    for s, e in sorted(intervals, key=lambda x: x[1]):
        if s >= end:
            count, end = count + 1, e
    return count

assert max_non_overlapping([(1, 2), (2, 3), (3, 4), (1, 3)]) == 3
```

“最少删几个使其不重叠”就是总数减去这个值。

### 往排好序的列表里插入

日历常见的需求：已有预订互不重叠且有序，新来一个，能不能订？用[二分查找](binary-search.md)找到插入位置，只需检查左右两个邻居。

```python
from bisect import bisect_left

class Calendar:
    def __init__(self):
        self.items = []

    def book(self, s, e):
        if s >= e:
            raise ValueError("empty interval")
        i = bisect_left(self.items, (s, e))
        if i and self.items[i - 1][1] > s:
            return False
        if i < len(self.items) and self.items[i][0] < e:
            return False
        self.items.insert(i, (s, e))
        return True

c = Calendar()
assert [c.book(10, 20), c.book(15, 25), c.book(20, 30), c.book(5, 10)] == [True, False, True, True]
```

查找是 O(log n)，但 `insert` 要搬动数组，单次 O(n)。量大时换平衡树。

## 取舍

| 问题 | 排序依据 |
|---|---|
| 合并、求并集、查空档 | 起点 |
| 选最多不重叠、用最少的点覆盖 | 终点 |
| 最大并发量 | 事件时间 |
| 数据不断变化并反复查重叠 | 有序结构或区间树（interval tree） |

## 工业应用

- PostgreSQL 有范围类型，并可用排他约束（exclusion constraint）让数据库拒绝重叠的预订，见[文档](https://www.postgresql.org/docs/current/rangetypes.html)。比应用层“先查再插”可靠：后者在并发下两个请求可能都通过检查（见[写偏斜](write-skew.md)）。

## 理解检查

1. 两个半开区间重叠的条件是什么？
   答：`a.start < b.end and b.start < a.end`。
2. 为什么选最多不重叠区间不能按起点排序贪心？
   答：最早开始的可能很长，挡掉很多短区间。
3. 闭区间时事件扫描要改哪里？
   答：同一时刻要先 +1 再 −1。
4. 迁移：合并多名员工的忙碌时间后，怎样找共同空闲？
   答：全部区间放一起合并，相邻两段之间的缝隙就是空闲。

## 练习

实现“插入区间”：给有序且不重叠的列表和一个新区间，返回合并后的结果，要求 O(n) 且不重新排序。完成标准：空列表、插在最前、最后、覆盖全部、首尾相接五种用例通过。

## 深入：代表题目与工程应用

Merge Intervals、Insert Interval、Non-overlapping Intervals、Minimum Number of Arrows to Burst Balloons（闭区间，端点相等算射中）、Meeting Rooms II（付费题，即上面的最大并发）、My Calendar I。工程上同类问题：预订冲突、IP 段归并、下载的字节范围拼接、维护窗口排期。
