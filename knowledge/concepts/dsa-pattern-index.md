---
slug: dsa-pattern-index
title: DSA Pattern Index
zh: 按 Pattern 找题
kind: guide
short: 从题面的信号反查解法类别、对应页面、代表题和工程用途
importance: core
difficulty: 1
depth: L2
depth_why: 读完题能在几分钟内说出候选 Pattern 和排除其他 Pattern 的理由
prerequisites: []
related: [coding-interview, complexity-analysis]
capabilities: [CAP-01]
refs: [RES-GEN-02]
sources:
  - https://leetcode.com/studyplan/leetcode-75/
  - https://github.com/iamBelugax/neetcode-250
checked: 2026-12-27
---

## 怎么用这一页

拿到一道题，例如“给一个长度 10⁵ 的整数数组，有正有负，求和等于 k 的子数组个数”，先不要写代码，按三步走：

1. **看数据范围。** 粗略经验：n ≤ 20 可以指数枚举；n ≤ 几千可以 O(n²)；n 到 10⁵ 左右通常要 O(n) 或 O(n log n)。上面这题排除了双重循环。
2. **找信号。** 在下面的表里对照“认出信号”。这题是“子数组之和恰好为 k”且含负数，指向[前缀和](prefix-sum.md)，不是[滑动窗口](two-pointers-sliding-window.md)。
3. **说出不成立的理由。** 讲清为什么另一个看起来像的方法不行，比直接报答案更有说服力。

信号只是线索，不是定理。一道题常常要组合两种 Pattern。

## 总表

类别按 LeetCode 75 学习计划（18 类）和 NeetCode roadmap（18 类）合并。NeetCode 官网页面无法直接读取，它的类别是按公开的第三方整理仓库核对的。代表题用 LeetCode 的英文题名，可直接搜索。

### 序列与查找

| 类别 | 认出信号 | 页面 | 代表题 | 工程里在哪 |
|---|---|---|---|---|
| Array / String | 原地改、读写指针、左右扫描 | [数组与链表](array-and-linked-list.md) | Product of Array Except Self、String Compression | 缓冲区原地压缩 |
| Hash Map / Set | “见过吗”、计数、分组 | [哈希表](hash-table.md) | Two Sum、Group Anagrams、Longest Consecutive Sequence | 去重、索引、Hash Join |
| Two Pointers | 有序数组找一对、两端收缩 | [双指针](two-pointers-sliding-window.md) | Container With Most Water、3Sum | 归并两路有序数据 |
| Sliding Window | 连续子串的最长、最短 | [滑动窗口](two-pointers-sliding-window.md) | Longest Substring Without Repeating Characters、Minimum Window Substring | 滑动窗口限流 |
| Prefix Sum | 区间和、恰好为 k、含负数 | [前缀和](prefix-sum.md) | Find Pivot Index、Subarray Sum Equals K、Range Sum Query 2D - Immutable | 累积计数器做差 |
| Binary Search | 有序，或答案可行性单调 | [二分查找](binary-search.md) | Koko Eating Bananas、Find Peak Element、Search in Rotated Sorted Array | git bisect |

### 栈、队列、链表、堆

| 类别 | 认出信号 | 页面 | 代表题 | 工程里在哪 |
|---|---|---|---|---|
| Stack | 嵌套、撤销、最近未完成 | [栈与队列](stack-and-queue.md) | Valid Parentheses、Decode String、Asteroid Collision | 解析器、调用栈 |
| Queue | 按到达顺序、时间窗口内的事件 | [栈与队列](stack-and-queue.md) | Number of Recent Calls、Dota2 Senate | 任务排队 |
| Monotonic Stack | 下一个更大、更小；柱状图面积 | [单调栈](monotonic-stack.md) | Daily Temperatures、Online Stock Span、Largest Rectangle in Histogram | 时间窗口内的最值 |
| Linked List | 改指针、快慢指针、合并 | [数组与链表](array-and-linked-list.md) | Reverse Linked List、Merge Two Sorted Lists、Linked List Cycle | LRU 链表 |
| Heap | 反复取最值、Top-K、多路合并 | [堆](heap.md) | Kth Largest Element in an Array、Merge k Sorted Lists、Find Median from Data Stream | 定时器、调度 |
| 设计题 | 几个操作都要 O(1) | [LRU Cache](lru-cache.md) | LRU Cache、Min Stack | 缓存淘汰 |

### 树、图、搜索

| 类别 | 认出信号 | 页面 | 代表题 | 工程里在哪 |
|---|---|---|---|---|
| Binary Tree (DFS / BFS) | 层级结构，问深度、路径、某一层 | [二叉树遍历](binary-tree-traversal.md) | Maximum Depth of Binary Tree、Binary Tree Right Side View、Lowest Common Ancestor of a Binary Tree | 语法树、目录树 |
| Binary Search Tree | 动态数据，要顺序 | [二叉搜索树](binary-search-tree.md) | Validate Binary Search Tree、Delete Node in a BST | 有序索引的基础 |
| Trie | 大量字符串共享前缀 | [Trie](trie.md) | Implement Trie (Prefix Tree)、Search Suggestions System、Word Search II | 路由最长前缀匹配 |
| Backtracking | 列出所有方案，n 很小 | [递归与回溯](recursion-backtracking.md) | Subsets、Combination Sum、Permutations、Word Search | 约束求解 |
| Graphs (DFS / BFS) | 连通、最少步数、网格 | [图与遍历](graph-traversal.md) | Number of Provinces、Rotting Oranges、Keys and Rooms | 依赖分析、可达性 |
| Topological Sort | 先后依赖、判环 | [拓扑排序](topological-sort.md) | Course Schedule、Course Schedule II | 构建与部署顺序 |
| Union-Find | 不断合并分组，问是否同组 | [并查集](union-find.md) | Redundant Connection、Accounts Merge、Min Cost to Connect All Points | 聚类、合并重复账户 |
| Shortest Path | 边带权重的最小代价 | [最短路](shortest-path.md) | Network Delay Time、Cheapest Flights Within K Stops | 网络路由 |

### 优化与其他

| 类别 | 认出信号 | 页面 | 代表题 | 工程里在哪 |
|---|---|---|---|---|
| 1-D DP | 最值或方案数，子问题重叠，一个下标描述状态 | [动态规划](dynamic-programming.md) | Climbing Stairs、House Robber、Coin Change | 分段代价优化 |
| 2-D DP | 两个序列、网格、容量 | [动态规划](dynamic-programming.md) | Unique Paths、Longest Common Subsequence、Edit Distance | 文本 diff |
| Greedy | 排序后每步选当前最好，且能证明 | [贪心](greedy.md) | Jump Game、Gas Station | 压缩编码 |
| Intervals | 起止时间、重叠、合并 | [区间](intervals.md) | Merge Intervals、Non-overlapping Intervals、Minimum Number of Arrows to Burst Balloons | 日程与预订冲突 |
| Bit Manipulation | 成对抵消、子集掩码、O(1) 空间 | [位运算](bit-manipulation.md) | Single Number、Counting Bits | 权限位、bitmap |
| Math & Geometry | 模拟、矩阵旋转、数论 | 本页下一节 | Rotate Image、Spiral Matrix、Pow(x, n) | 图像与哈希计算 |

## Math & Geometry：三个常用动作

这一类没有单独页面。反复出现的是三件事：辗转相除求最大公约数、快速幂（把指数按二进制拆开）、矩阵旋转等于“转置再左右翻转”。

```python
def gcd(a, b):
    while b:
        a, b = b, a % b
    return a

def power(x, n):                # n >= 0
    result = 1
    while n:
        if n & 1:
            result *= x
        x *= x
        n >>= 1
    return result

def rotate(m):                  # 顺时针 90 度
    return [list(row)[::-1] for row in zip(*m)]

assert gcd(48, 18) == 6 and gcd(7, 0) == 7
assert power(3, 13) == 3 ** 13 and power(5, 0) == 1
assert rotate([[1, 2], [3, 4]]) == [[3, 1], [4, 2]]
```

## 一个示范（虚构的对话）

> 题目：给一批会议的起止时间，最少要几间会议室？
>
> “n 可能到 10⁵，两两比较太慢。输入是起止时间，属于区间类。我要的是任一时刻重叠的最大数量。办法一：把开始和结束分别排序后扫描；办法二：按开始排序，用最小堆保存各房间的结束时间。两者都是 O(n log n)。我选堆，因为追问‘分配到哪一间’时容易扩展。端点相等时，先结束再开始，不需要新房间，我先和你确认这一点。”

讲法的要点见[编码面试](coding-interview.md)。

## 理解检查

1. 数组含负数，求和至少为 k 的最短子数组，为什么普通滑动窗口不行？
   答：扩大窗口和不一定变大，左端何时收缩没有依据。要用前缀和配合单调队列。
2. “最少需要几步把锁转到目标密码”属于哪一类？
   答：无权图最短路。状态是点，拨一下是边，用 BFS。
3. n = 15，要求列出所有满足条件的分组，可以指数枚举吗？
   答：2¹⁵ = 32768，可以。回溯或位掩码枚举都行。
4. 迁移：服务要按依赖顺序启动，还要发现循环依赖，查哪一行？
   答：Topological Sort。

## 练习

任选总表里 6 个不同类别各一题。每题先只写三行：信号、选定的 Pattern、排除掉的另一个 Pattern 及原因；然后从空白实现并测试空输入、单元素和重复值。完成标准：写码中途没有换 Pattern，换了就记下第一步漏看了什么。
