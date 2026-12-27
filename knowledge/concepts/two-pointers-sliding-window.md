---
slug: two-pointers-sliding-window
title: Two Pointers and Sliding Window
zh: 双指针与滑动窗口
kind: lesson
short: 用两个只向前走的下标维护一段范围，避免重复计算，把 O(n²) 降到 O(n)
importance: core
difficulty: 2
depth: L3
depth_why: 能说清指针为什么可以安全移动，知道什么条件下这招不成立
prerequisites: [array-and-linked-list, hash-table]
related: [binary-search, tcp, rate-limiting]
capabilities: [CAP-01]
refs: [RES-GEN-02]
sources:
  - https://rfc-editor.org/rfc/rfc9293.html
checked: 2026-12-27
---

## 是什么

在序列上放两个下标，按规则移动它们。两个下标从两端向中间走叫**对撞指针**；同向走、中间夹着一段连续子序列叫**滑动窗口（sliding window）**。

## 为什么需要

要在一个字符串里找**最长的不含重复字符的连续子串**，比如 `abcabcbb` 的答案是 `abc`，长度 3。字符串可能有 10 万个字符。

## 最简单的办法

枚举每个起点和终点，检查这一段有没有重复。

## 它哪里不够

子串约有 n²/2 个，每个还要再扫一遍，O(n³)。浪费在哪里？检查完 `s[0..4]` 之后检查 `s[0..5]`，前面的内容又看了一遍。如果 `s[2..5]` 已经有重复，任何包含它的更长子串都不用看。

## 怎么工作

### 滑动窗口

维护窗口 `[left, right]`，保证**窗口内没有重复**。`right` 每次进一格；如果新字符让约束被破坏，就把 `left` 向右推到约束恢复。

用[哈希表](hash-table.md)记每个字符最后出现的位置，`left` 可以直接跳过去。

```python
def longest_unique(s):
    last, left, best = {}, 0, 0
    for right, ch in enumerate(s):
        if ch in last and last[ch] >= left:
            left = last[ch] + 1          # 跳过上一次出现
        last[ch] = right
        best = max(best, right - left + 1)
    return best

print(longest_unique("abcabcbb"), longest_unique("abba"), longest_unique(""))
```

输出 `3 2 0`。`last[ch] >= left` 不能省：`abba` 读到最后的 `a` 时，它上次出现已经在窗口外，省掉判断会让 `left` 倒退。

两个指针都只向右，各走最多 n 步，总共 O(n)。

### 对撞指针

**有序**数组里找两数之和为 target：左指针在最小值，右指针在最大值。

```python
def two_sum_sorted(a, target):
    i, j = 0, len(a) - 1
    while i < j:
        s = a[i] + a[j]
        if s == target:
            return i, j
        if s < target:
            i += 1
        else:
            j -= 1
    return None

print(two_sum_sorted([1, 3, 4, 8, 11], 12))
```

输出 `(0, 4)`。为什么敢移动？当和太小时，`a[i]` 配上**最大**的数都不够，它配任何数都不够，可以永久丢掉。每一步排除一个元素，这个论证就是正确性证明。

### 可以套用的框架

求“满足条件的最长窗口”：右端扩张；不满足时收缩左端；满足后更新答案。
求“满足条件的最短窗口”：右端扩张；**只要满足**就更新答案并收缩左端。

### 什么时候不成立

窗口要求单调性：扩大只会让约束更难（或更容易）满足。反例：求和恰好为 k 的子数组，如果有**负数**，扩大窗口和可能变小，左指针何时移动就无从判断。这时改用[前缀和](prefix-sum.md)加哈希表。

### 快慢指针

两个指针同向但速度不同，常用于链表。判环：慢指针每次一步，快指针每次两步。没有环时快指针先走到头；有环时两者都进入环里，每走一步距离缩短 1，必然相遇。只用 O(1) 额外空间，而用 `set` 记访问过的节点要 O(n)。

```python
class Node:
    def __init__(self, v):
        self.v, self.next = v, None

def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:
            return True
    return False

a, b, c = Node(1), Node(2), Node(3)
a.next, b.next = b, c
before = has_cycle(a)
c.next = b
print(before, has_cycle(a))
```

输出 `False True`。

## 取舍

| 得到 | 付出或前提 |
|---|---|
| O(n²) 以上降到 O(n) | 需要单调性或有序 |
| 额外空间很小 | 边界和收缩条件容易写错 |
| 能处理数据流（只需保留窗口内容） | 只适用于连续区间，不适用于任意子集 |

为了用对撞指针而先排序，代价是 O(n log n)，并且丢失原下标。

## 工业应用

- [TCP](tcp.md) 用**发送窗口**控制已发出但未确认的数据量，确认到达后窗口向前滑动（见 [RFC 9293](https://rfc-editor.org/rfc/rfc9293.html)）。思想相同，规则复杂得多。
- [限流](rate-limiting.md)里的滑动窗口计数：只统计最近一段时间内的请求，过期的从左端移出。

## 理解检查

1. 滑动窗口里有 `while` 嵌在 `for` 里，为什么仍是 O(n)？
   答：左指针全程只增不减，最多移动 n 次。
2. 找“和至少为 k 的最短子数组”，全是正数时怎么做？有负数呢？
   答：全正数用滑动窗口。有负数时单调性不成立，需要前缀和配合单调队列等方法。
3. 对撞指针能直接用在无序数组上吗？
   答：不能，“移哪边”的论证依赖有序。无序时用哈希表。
4. 迁移：限制每个用户任意 60 秒内最多 100 次请求，怎么实现？
   答：每个用户一个时间戳队列，新请求到来时弹出 60 秒之前的，长度小于 100 才接受。

## 练习

写“包含给定所有字符的最短子串”。完成标准：能说出“窗口满足条件”用什么计数判断，并与 O(n³) 暴力版本在随机短字符串上对拍一致。

## 深入：代表题目与工程应用

| 题目 | 类型 |
|---|---|
| Move Zeroes、Is Subsequence | 同向读写指针 |
| Container With Most Water、Max Number of K-Sum Pairs、3Sum | 对撞指针 |
| Maximum Average Subarray I、Maximum Number of Vowels in a Substring of Given Length | 定长窗口 |
| Max Consecutive Ones III、Longest Substring Without Repeating Characters | 变长窗口求最长 |
| Minimum Window Substring | 变长窗口求最短 |

工程上：归并两个按时间排序的事件流是两个指针各走各的；[限流](rate-limiting.md)和监控里的“最近 N 秒”是按时间推进的窗口。
