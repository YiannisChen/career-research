---
slug: complexity-analysis
title: Complexity Analysis
zh: 复杂度分析
kind: lesson
short: 用输入规模增大时操作次数怎样增长，来预测程序会不会慢到不能用
importance: core
difficulty: 1
depth: L3
depth_why: 能看着代码说出时间和空间复杂度，并判断给定数据规模下能不能接受
prerequisites: []
related: [array-and-linked-list, hash-table, benchmarking]
capabilities: [CAP-01]
refs: [RES-GEN-01]
sources:
  - https://github.com/python/cpython/blob/main/Doc/library/collections.rst
  - https://github.com/python/cpython/blob/main/Objects/listobject.c
checked: 2026-12-27
---

## 是什么

一种不用运行程序就能估计它“规模变大后会怎样”的方法。记号 `O(n²)` 读作 big-O，意思是：当输入规模 n 足够大时，操作次数的增长不超过 n² 的某个常数倍。

## 为什么需要

你写了一个功能：检查注册邮箱列表里有没有重复。测试数据 100 条，瞬间完成。上线后有 20 万条，它跑了十几分钟还没结束。代码没有 bug，问题在于工作量随数据增长的方式。

## 最简单的办法

运行一下，用秒表计时。

```python
def has_dup_slow(items):
    steps = 0
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            steps += 1
            if items[i] == items[j]:
                return True, steps
    return False, steps

def has_dup_fast(items):
    seen, steps = set(), 0
    for x in items:
        steps += 1
        if x in seen:
            return True, steps
        seen.add(x)
    return False, steps

for n in (1000, 2000, 4000):
    data = list(range(n))          # 没有重复，是最坏情况
    print(n, has_dup_slow(data)[1], has_dup_fast(data)[1])
```

输出：

```text
1000 499500 1000
2000 1999000 2000
4000 7998000 4000
```

## 它哪里不够

计时的结果依赖机器、语言和当时的负载，而且小数据会骗人：100 条时两种写法都“很快”。上面我们改成数**操作次数**，规律就出来了：n 翻倍，第一种的次数变成约 4 倍，第二种变成 2 倍。这个“翻倍后变几倍”才是跟机器无关、能外推的东西。

按这个规律外推到 20 万条：第一种约 2×10¹⁰ 次比较。假设纯 Python 每秒做约 10⁷ 次简单操作（只是数量级假设），要 2,000 秒。第二种 20 万步，不到一秒。

## 怎么工作

### 只保留增长最快的部分

`has_dup_slow` 的精确次数是 n(n−1)/2 = 0.5n² − 0.5n。n 很大时 −0.5n 可以忽略；系数 0.5 取决于你把什么算作“一步”，也丢掉。剩下 O(n²)。

### 从代码读复杂度

| 代码形状 | 复杂度 | 原因 |
|---|---|---|
| 取数组第 i 个元素 | O(1) | 与 n 无关 |
| 每次把范围砍半（[二分查找](binary-search.md)） | O(log n) | 2²⁰ 约一百万，只要约 20 步 |
| 单层遍历 | O(n) | 每个元素一次 |
| 排序 | O(n log n) | 通用比较排序的下限就在这里 |
| 两层嵌套遍历 | O(n²) | 内层次数乘外层次数 |
| 枚举所有子集 | O(2ⁿ) | 每个元素选或不选 |

组合规则：先后两段**相加**（只留大的那项），嵌套**相乘**。两个输入大小不同时保留两个变量，例如 O(n·m)，不要都写成 n。

### 容易看错的地方：隐藏的循环

`if x in some_list` 看起来是一行，实际是一次遍历。放在循环里就是 O(n²)。同样，`list.pop(0)` 和 `list.insert(0, v)` 要搬动整个列表，是 O(n)（[Python 文档](https://github.com/python/cpython/blob/main/Doc/library/collections.rst)）。

### 最坏、平均、均摊

- **最坏情况**：最不利的输入。面试默认说这个。
- **平均情况**：对输入或哈希值做随机性假设后的期望。[哈希表](hash-table.md)查找平均 O(1)，最坏 O(n)。
- **均摊（amortized）**：偶尔一次很贵，但摊到一长串操作上每次很便宜。Python 的 `list.append` 就是这样：空间不够时按比例多申请（见 [CPython 源码注释](https://github.com/python/cpython/blob/main/Objects/listobject.c)），细节在[数组与链表](array-and-linked-list.md)。

### 空间复杂度

数**额外**用掉的内存。`has_dup_fast` 用 O(n) 的集合换掉了一层循环。递归也占空间：每层调用占一个栈帧，递归深度 n 就是 O(n)。

### 用数据规模倒推

按上面“每秒 10⁷ 步”的假设，想在约 1 秒内完成：

| n 的量级 | 大致可接受 |
|---|---|
| 20 | O(2ⁿ) |
| 1,000 | O(n²) |
| 100,000 | O(n log n) |
| 10,000,000 | O(n) |

读题时先看规模，往往就知道该找哪一类算法。

### 走一遍分析

拿一段常见代码练习：对每个用户，统计他和其他用户有多少共同标签。

1. 先定变量：用户数 n，每个用户最多 m 个标签。
2. 外面两层循环遍历用户对，约 n²/2 对。
3. 里面求两个标签集合的交集：如果标签已经是 set，代价约为 O(m)；如果是 list，用 `in` 逐个查是 O(m²)。
4. 相乘：O(n²·m) 或 O(n²·m²)。

n = 1 万、m = 20 时，前者约 10⁹，已经太慢。改进不是把内层写得更快，而是换思路：建一张“标签 → 拥有它的用户”的表（倒排索引），只处理真正有共同标签的用户对。代价取决于每个标签有多少人用；若某个标签人人都有，最坏情况仍是 n²。这说明分析结论依赖你对数据分布的假设，要说出来。

## 取舍

big-O 丢掉了常数和小规模行为，这是它的力量，也是它的盲区：

- n 只有几十时，O(n²) 的简单循环常常比复杂结构快。
- 同是 O(n)，连续内存遍历和到处跳指针的实际速度可能差很多。
- 系统里更贵的往往不是 CPU 步数，而是读盘次数和网络往返，要数那个单位（见[页与磁盘读写](page-and-disk-io.md)）。

所以先用复杂度排除不可行的方案，再用[测量](benchmarking.md)在剩下的里面选。

## 工业应用

同一套思路换个计数单位就能用在别处：数据库里数“读几页”，[Join 算法](join-algorithms.md)里比较嵌套循环和哈希连接，服务接口里数“每个请求查几次数据库”（循环里逐条查询是典型的线性放大）。

## 理解检查

1. 一段代码先排序（O(n log n)），再对每个元素做一次二分查找。总复杂度？
   答：两段相加，O(n log n) + n·O(log n) = O(n log n)。
2. 循环 `for x in a: if x in b:`，a、b 是长度 n、m 的列表。复杂度？怎么改？
   答：O(n·m)。先把 b 转成 set，变成平均 O(n + m)，多用 O(m) 空间。
3. “append 是 O(1)”和“某一次 append 花了很久”矛盾吗？
   答：不矛盾。O(1) 是均摊的，扩容那一次要复制全部元素，是 O(n)。
4. 迁移：一个接口对订单列表里的每一单单独查一次用户表。订单从 10 条变 1,000 条会怎样？
   答：数据库往返从 10 次变 1,000 次，延迟线性增长。应该一次批量查询或用 JOIN。

## 练习

任选自己写过的三个函数，分别写出时间和空间复杂度，再把输入放大一倍、两倍，数操作次数或计时。完成标准：测到的增长倍数和你的判断一致；不一致时能指出漏掉的那个隐藏循环。
