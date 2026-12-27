---
slug: dynamic-programming
title: Dynamic Programming
zh: 动态规划
kind: lesson
short: 子问题反复出现时，每个只算一次并存起来，用小问题的答案拼出大问题
importance: core
difficulty: 3
depth: L3
depth_why: 能从递归出发定义状态和转移，写出记忆化和填表两个版本
prerequisites: [recursion-backtracking]
related: [graph-traversal, binary-search]
capabilities: [CAP-01]
refs: [RES-GEN-02]
sources:
  - https://github.com/git/git/blob/master/Documentation/diff-algorithm-option.adoc
checked: 2026-12-27
---

## 是什么

动态规划（DP, Dynamic Programming）是一种解题方法：把问题拆成更小的子问题，**每个子问题只解一次**，存下结果供复用。

## 为什么需要

硬币面值 `1, 3, 4`，凑出金额 6 最少要几枚？

## 最简单的办法

**贪心**：每次拿最大的。4 → 剩 2 → 1 + 1，共 3 枚。

## 它哪里不够

正确答案是 3 + 3，2 枚。局部最优不等于整体最优。那就穷举：最后一枚可能是 1、3 或 4，分别递归解决剩余金额。

```python
calls = 0
def coins_brute(amount):
    global calls
    calls += 1
    if amount == 0:
        return 0
    return 1 + min(coins_brute(amount - c) for c in (1, 3, 4) if c <= amount)

print(coins_brute(20), calls)
```

输出 `5 20736`。金额才 20 就调用了两万多次，再大会爆炸。原因是 `coins_brute(14)` 之类的同一个子问题被沿不同路径算了无数遍。

## 怎么工作

### 两个前提

1. **最优子结构**：大问题的最优解由子问题的最优解组成。
2. **子问题重叠**：同样的子问题反复出现。只有第一条而不重叠，普通分治就够了。

### 记忆化（自顶向下）

[递归](recursion-backtracking.md)照写，加一个缓存。

```python
from functools import cache

@cache
def coins(amount):
    if amount == 0:
        return 0
    return 1 + min(coins(amount - c) for c in (1, 3, 4) if c <= amount)

print(coins(6), coins(20), coins.cache_info().currsize)
```

输出 `2 5 21`：21 个不同子问题，每个只算一次。

### 填表（自底向上）

按依赖顺序从小到大算，没有递归深度问题。

```python
def coin_change(coins, amount):
    INF = float("inf")
    dp = [0] + [INF] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a:
                dp[a] = min(dp[a], dp[a - c] + 1)
    return dp[amount] if dp[amount] < INF else -1

print(coin_change([1, 3, 4], 6), coin_change([5], 3))
```

输出 `2 -1`。时间 O(金额 × 面值种数)。

### 设计 DP 的四个问题

1. **状态**：用一句话说清 `dp[x]` 是什么。这步决定成败。
2. **转移**：最后一步有哪些选择？
3. **边界**：最小的子问题答案是多少？
4. **顺序**：算 `dp[x]` 时它依赖的都已算好。

### 二维例子：编辑距离

把 `kitten` 改成 `sitting`，每次插入、删除或替换一个字符，最少几步？

状态：`dp[i][j]` 是 a 的前 i 个字符变成 b 的前 j 个字符的最少步数。看最后一个字符：删掉、插入，或对齐（相同不花钱，不同替换一次）。

```python
def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1,            # 删除
                           cur[j - 1] + 1,         # 插入
                           prev[j - 1] + (x != y)))  # 替换或保留
        prev = cur
    return prev[-1]

print(edit_distance("kitten", "sitting"))
```

输出 `3`。因为每一行只依赖上一行，空间从 O(nm) 压到 O(m)。

### 常见类型

| 类型 | 状态长什么样 |
|---|---|
| 一维序列 | 以第 i 个结尾或前 i 个的最优值 |
| 两个序列 | 两个前缀 `(i, j)` |
| 背包 | 前 i 件物品、容量 w |
| 区间 | 子串 `[l, r]` |

### 看着表长出来

硬币 `1, 3, 4`，金额 0 到 6：

| 金额 | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| dp | 0 | 1 | 2 | 1 | 1 | 2 | 2 |

算 `dp[6]` 时看三个更小的格子：`dp[5]`、`dp[3]`、`dp[2]`，取最小值 1（即 `dp[3]`）再加 1。

如果题目还要**给出具体是哪些硬币**，就在更新时记下每个金额最后用了哪一枚，最后从目标金额往回走。

顺序也会改变含义。求“凑法有多少种”时，外层循环硬币、内层循环金额，得到的是组合（`1+3` 和 `3+1` 算一种）；反过来得到的是排列。写之前要先说清自己数的是什么。

## 取舍

| 记忆化 | 填表 |
|---|---|
| 写起来贴近递归，只算用到的状态 | 无递归深度限制，便于压缩空间 |
| 有函数调用开销 | 要自己想清计算顺序 |

状态数太大（例如要记“已选哪些元素”的 2ⁿ 种）时，DP 也只能处理小规模。如果能证明贪心正确，贪心更简单。

## 工业应用

文本比较是典型场景：找两份文件最短的增删脚本，与编辑距离属于同一类问题。Git 默认的 diff 算法是 [Myers 算法](https://github.com/git/git/blob/master/Documentation/diff-algorithm-option.adoc)，文档称之为基本的贪心 diff 算法，它在这类问题上比逐格填表省得多。缓存子问题结果的思想也就是[缓存](caching.md)。

## 理解检查

1. 爬楼梯每次 1 或 2 级，到第 n 级有几种走法？状态和转移？
   答：`dp[n] = dp[n-1] + dp[n-2]`，`dp[0] = dp[1] = 1`。
2. 归并排序也把问题拆小，为什么不叫 DP？
   答：子问题互不重叠，缓存没有用处。
3. 为什么上面硬币问题贪心失败而 DP 正确？
   答：DP 比较了最后一枚的所有可能，贪心只认最大面值。
4. 迁移：一条街上的房子不能偷相邻两家，求最大金额。
   答：`dp[i] = max(dp[i-1], dp[i-2] + v[i])`，只需两个变量。

## 练习

做“最长公共子序列”：先写暴力递归，再加缓存，再改填表，最后还原出子序列本身。完成标准：三个版本在随机短串上结果一致。

## 深入：代表题目与工程应用

### 二维 DP：网格、双序列、容量

网格走法：只能向右或向下，`dp[i][j] = dp[i-1][j] + dp[i][j-1]`。双序列：最长公共子序列（LCS），末字符相同则 `dp[i-1][j-1] + 1`，否则舍掉其中一个末字符取大。0/1 背包：每件物品选或不选，压成一维时容量要**倒序**，否则同一件会被用多次。

```python
def unique_paths(rows, cols):
    row = [1] * cols
    for _ in range(rows - 1):
        for j in range(1, cols):
            row[j] += row[j - 1]          # 上方 + 左方
    return row[-1]

def lcs(a, b):                            # 返回子序列本身
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i, x in enumerate(a, 1):
        for j, y in enumerate(b, 1):
            dp[i][j] = dp[i-1][j-1] + 1 if x == y else max(dp[i-1][j], dp[i][j-1])
    i, j, out = len(a), len(b), []
    while i and j:                        # 从右下角倒推
        if a[i-1] == b[j-1]:
            out.append(a[i-1])
            i, j = i - 1, j - 1
        elif dp[i-1][j] >= dp[i][j-1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(out))

def knapsack(items, cap):                 # items: (重量, 价值)
    dp = [0] * (cap + 1)
    for w, v in items:
        for c in range(cap, w - 1, -1):   # 倒序
            dp[c] = max(dp[c], dp[c - w] + v)
    return dp[cap]

assert unique_paths(3, 7) == 28 and unique_paths(1, 1) == 1
assert lcs("abcde", "ace") == "ace" and lcs("abc", "") == ""
assert knapsack([(6, 7), (5, 5), (5, 5)], 10) == 10
```

还有一类是“位置 × 状态”：股票买卖带手续费，每天只有两种状态（持股、空仓），`cash = max(cash, hold + p - fee)`，`hold = max(hold, cash - p)`。

| 题目 | 类型 |
|---|---|
| N-th Tribonacci Number、Min Cost Climbing Stairs、House Robber | 一维 |
| Domino and Tromino Tiling | 一维，先手推几项找递推 |
| Unique Paths、Longest Common Subsequence、Edit Distance | 二维 |
| Best Time to Buy and Sell Stock with Transaction Fee | 状态机 |
| Partition Equal Subset Sum、Coin Change II | 背包 |

工程上：文本 diff 与编辑距离同类；在多种分段或批处理方案里求总代价最小，也常能写成 DP。
