---
slug: greedy
title: Greedy
zh: 贪心
kind: lesson
short: 每步取当前最好的选择且不回头，只有能证明这样不吃亏时才正确
importance: useful
difficulty: 2
depth: L3
depth_why: 能用交换论证说明一个贪心为什么对，或给出反例说明它错
prerequisites: [intervals, complexity-analysis]
related: [dynamic-programming, heap]
capabilities: [CAP-01]
refs: [RES-GEN-02]
sources:
  - https://www.rfc-editor.org/rfc/rfc1951.html
checked: 2026-12-27
---

## 是什么

**贪心（greedy）**：按某个标准排好次序，每步做当下最优的决定，之后不撤销。

## 为什么需要

一个场地一天收到很多活动申请，时间互相重叠，想接尽量多的场次。申请有 50 个时，所有组合是 2⁵⁰ 种。

## 最简单的办法

枚举所有子集，留下不冲突且个数最多的。

## 它哪里不够

指数级。贪心只要排序加一次扫描，但“按什么贪”有很多候选：最早开始、时长最短、最早结束。前两个都能举出反例。最短优先：`[1,5)`、`[4,7)`、`[6,11)`，先选中间最短的就只能得到 1 场，实际能接两端 2 场。

## 怎么工作

### 交换论证

证明“最早结束优先”：设某个最优方案的第一场是 X，贪心选的是结束最早的 G。G 的结束不晚于 X，把 X 换成 G 不会和后面的场次冲突，场数不变。所以存在以 G 开头的最优方案；对剩下的时间重复同样论证。代码见[区间问题](intervals.md)。

套路是：**任取一个最优解，把它逐步改成贪心解，且不变差。** 做不到就怀疑贪心是错的。

### 维护“目前最好能做到哪”

跳跃游戏：`a[i]` 是在 i 处最远能跳几步，能否到终点？只需记住最远可达位置。

```python
def can_jump(a):
    reach = 0
    for i, step in enumerate(a):
        if i > reach:
            return False
        reach = max(reach, i + step)
    return True

assert can_jump([2, 3, 1, 1, 4]) and not can_jump([3, 2, 1, 0, 4])
assert can_jump([0])
```

### 用暴力对拍找反例

自己想出的贪心，最快的检验是和穷举比较。下面检验硬币问题“总拿最大面值”：

```python
def greedy_coins(coins, n):
    used = 0
    for c in sorted(coins, reverse=True):
        used, n = used + n // c, n % c
    return used

def best_coins(coins, n):
    dp = [0] + [10**9] * n
    for a in range(1, n + 1):
        dp[a] = min(dp[a - c] + 1 for c in coins if c <= a)
    return dp[n]

bad = next(n for n in range(1, 100) if greedy_coins([1, 3, 4], n) != best_coins([1, 3, 4], n))
print(bad, greedy_coins([1, 3, 4], bad), best_coins([1, 3, 4], bad))
```

输出 `6 3 2`：凑 6 时贪心用 4+1+1，最优是 3+3。面值换成 1、5、10、25 时这个贪心碰巧正确，说明正确性取决于输入的结构，而不是代码长相。此时改用[动态规划](dynamic-programming.md)。

## 取舍

| | 贪心 | 动态规划 |
|---|---|---|
| 做决定时 | 只看当前 | 比较所有选择的子问题结果 |
| 代价 | 常为 O(n log n) | 状态数 × 选择数 |
| 风险 | 错了不报错，只给次优答案 | 状态定义错 |

工程里有时**明知不是最优**仍用贪心当启发式，例如装箱时“先放大的”。这时要写明它是近似。

## 工业应用

- DEFLATE 压缩格式使用 Huffman 编码（[RFC 1951](https://www.rfc-editor.org/rfc/rfc1951.html)）。Huffman 的经典构造法就是贪心：每次合并频率最低的两个符号，用[堆](heap.md)实现。RFC 规定的是码表格式，编码器用什么方法求码长由实现决定。

## 理解检查

1. “最早结束优先”的交换论证关键一步是什么？
   答：把最优解的第一场换成结束更早的那场，不产生新冲突且数量不变。
2. 通过了样例是否说明贪心正确？
   答：不。要给出论证，或至少用随机数据和暴力解对拍。
3. 背包问题（每件只能拿一次）按价值重量比贪心对吗？
   答：不对。容量 10，物品（重 6 值 7）、（重 5 值 5）、（重 5 值 5）：贪心得 7，最优是 10。可分割时才对。
4. 迁移：任务有耗时，单机执行，想让平均完成时间最小，按什么顺序？
   答：耗时从短到长。交换任意相邻的“长在短前”会让总完成时间下降。

## 练习

做 Gas Station：环形路线上找能走完一圈的起点。先写 O(n²) 模拟，再写一次扫描版本。完成标准：能说出“从 s 出发在 j 断油，则 s 到 j 之间都不能当起点”的理由；随机小数据上两版对“是否有解”一致，且返回的起点确实能走完。

## 深入：代表题目与工程应用

Jump Game、Jump Game II、Gas Station、Partition Labels、Task Scheduler、Maximum Subarray（Kadane 算法，也可看作一维 DP）。
