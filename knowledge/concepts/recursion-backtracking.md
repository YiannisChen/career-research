---
slug: recursion-backtracking
title: Recursion and Backtracking
zh: 递归与回溯
kind: lesson
short: 递归把问题化成同样形状的更小问题；回溯在选择树上试一条路，走不通就撤销
importance: core
difficulty: 2
depth: L3
depth_why: 能先写清函数含义和终止条件，能画出选择树并做剪枝
prerequisites: [stack-and-queue]
related: [dynamic-programming, graph-traversal, binary-search-tree]
capabilities: [CAP-01]
refs: []
sources:
  - https://github.com/python/cpython/blob/main/Doc/library/sys.rst
checked: 2026-12-27
---

## 是什么

**递归（recursion）**：函数调用自己处理更小的同类问题。**回溯（backtracking）**：用递归枚举各种选择，每试完一个就撤销，回到原状试下一个。

## 为什么需要

计算一个文件夹的总大小。里面有文件，也有子文件夹，子文件夹里还有子文件夹，层数事先不知道。写固定层数的循环做不到。

## 最简单的办法

嵌套循环：第一层遍历顶层，第二层遍历子文件夹……

## 它哪里不够

数据有多深，就要多少层循环，而深度运行时才知道。可是每个子文件夹和整个文件夹**形状相同**：总大小 = 直接文件大小 + 各子文件夹的总大小。让函数调用自己即可。

## 怎么工作

### 写递归先写三件事

1. **函数的含义**：`size(node)` 返回以 node 为根的总大小。
2. **终止条件**：node 是文件，直接返回。
3. **缩小**：子节点一定比当前节点小，保证会停。

```python
def size(node):
    if isinstance(node, int):          # 文件
        return node
    return sum(size(c) for c in node.values())

tree = {"a.txt": 3, "src": {"b.py": 5, "lib": {"c.py": 7}}}
print(size(tree))
```

输出 `15`。写的时候相信“子调用会按定义返回正确结果”，只验证当前这一层，不要在脑中展开全部层数。

### 它实际怎么跑

每次调用在调用[栈](stack-and-queue.md)上压一帧，存参数和局部变量；返回时弹出。所以递归深度就是额外空间。CPython 默认限制递归深度，超过抛 `RecursionError`（[`sys.setrecursionlimit`](https://github.com/python/cpython/blob/main/Doc/library/sys.rst)）。链状数据深达几十万时，改用显式栈的循环更稳。

### 回溯：遍历选择树

问题：列出 `[1,2,3]` 的所有子集。每个元素“选或不选”，构成一棵三层的二叉树。

```mermaid
flowchart TB
  R["[ ]"] --> A["选 1"]
  R --> B["不选 1"]
  A --> C["选 2"]
  A --> D["不选 2"]
  B --> E["选 2"]
  B --> F["不选 2"]
```

图里只画了前两层。

```python
def subsets(nums):
    out, path = [], []
    def go(i):
        if i == len(nums):
            out.append(path.copy())    # 必须复制
            return
        path.append(nums[i])           # 做选择
        go(i + 1)
        path.pop()                     # 撤销
        go(i + 1)                      # 另一种选择
    go(0)
    return out

print(subsets([1, 2, 3]))
```

输出 `[[1, 2, 3], [1, 2], [1, 3], [1], [2, 3], [2], [3], []]`。整个过程共用一个 `path`，所以“做选择”和“撤销”必须成对；存结果时不复制的话，最后会得到一堆同一个空列表。

### 剪枝：提前放弃

八皇后：在 8×8 棋盘放 8 个互不攻击的皇后。无脑枚举每行的列号是 8⁸ ≈ 1,677 万种。放一个皇后时就检查冲突，冲突的整棵子树直接不进去。

```python
def queens(n):
    cols, d1, d2 = set(), set(), set()
    def place(row):
        if row == n:
            return 1
        total = 0
        for c in range(n):
            if c in cols or row + c in d1 or row - c in d2:
                continue                       # 剪枝
            cols.add(c); d1.add(row + c); d2.add(row - c)
            total += place(row + 1)
            cols.remove(c); d1.remove(row + c); d2.remove(row - c)
        return total
    return place(0)

print(queens(6), queens(8))
```

输出 `4 92`。用集合让冲突检查是 O(1)。

### 处理重复和顺序

候选里有重复元素时，例如 `[1, 2, 2]` 求所有不同子集，朴素回溯会把 `[1, 2]` 生成两次。办法是先排序，并规定：**同一层**里跳过和前一个相同的选择。不同层可以连续选两个 2，同一层不能“用另一个 2 重走一遍”。

```python
def unique_subsets(nums):
    nums, out, path = sorted(nums), [], []
    def go(start):
        out.append(path.copy())
        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i - 1]:
                continue
            path.append(nums[i])
            go(i + 1)
            path.pop()
    go(0)
    return out

print(unique_subsets([2, 1, 2]))
```

输出 `[[], [1], [1, 2], [1, 2, 2], [2], [2, 2]]`。`start` 保证只向后选，因此不会同时出现 `[1,2]` 和 `[2,1]`。这种“每个节点就是一个结果”的写法，和上面“叶子才是结果”的写法都常见，写之前先想清楚选择树长什么样。

## 取舍

| 得到 | 付出 |
|---|---|
| 代码直接对应问题结构 | 栈空间与深度成正比 |
| 回溯能穷尽所有解 | 最坏仍是指数级，剪枝只改善实际速度 |

如果不同的路径反复走到**相同的子问题**，例如斐波那契里 `f(3)` 被算很多遍，应该缓存结果，这就是[动态规划](dynamic-programming.md)。

## 工业应用

解析嵌套格式（JSON、语法树）、遍历目录和依赖树是递归的日常场景。[Agent Loop](agent-loop.md) 里让 agent 调用子 agent 时，也要像递归一样给出终止条件和深度上限，这是类比。

## 理解检查

1. 递归没有终止条件会怎样？
   答：栈帧不断增加，最终 `RecursionError` 或栈溢出。
2. 上面子集代码为什么要 `path.copy()`？
   答：`path` 是同一个列表对象，之后会被改掉。
3. 全排列和子集的选择树有什么不同？
   答：排列每层从“还没用过的元素”里选一个，叶子有 n! 个；子集每层决定一个元素选不选，叶子 2ⁿ 个。
4. 迁移：怎样找出数独的一个解？
   答：找一个空格，依次试合法数字，递归填下一个；返回失败就擦掉换下一个。找到即停。

## 练习

实现“组合总和”：给定正整数候选（可重复使用）和目标，列出所有组合且不重复。完成标准：能解释你用什么规则避免 `[2,3]` 和 `[3,2]` 同时出现。

## 深入：代表题目与工程应用

### 三个模板的差别

排列：每层从**所有没用过的**元素里选。组合：只向后选，避免同一组合换顺序重复。网格搜索：进入格子时做标记，离开时撤销。

```python
def permutations(nums):
    out, path, used = [], [], set()
    def go():
        if len(path) == len(nums):
            out.append(path.copy())
            return
        for i, x in enumerate(nums):
            if i not in used:
                used.add(i); path.append(x)
                go()
                used.remove(i); path.pop()
    go()
    return out

def combination_sum(cands, target):       # 正整数、互不相同、可重复使用
    cands, out, path = sorted(cands), [], []
    def go(start, rest):
        if rest == 0:
            out.append(path.copy())
            return
        for i in range(start, len(cands)):
            if cands[i] > rest:
                break                     # 已排序，后面更大
            path.append(cands[i])
            go(i, rest - cands[i])        # 传 i：可再次选自己
            path.pop()
    go(0, target)
    return out

def word_in_grid(grid, word):
    R, C = len(grid), len(grid[0])
    seen = set()
    def go(r, c, k):
        if k == len(word):
            return True
        if not (0 <= r < R and 0 <= c < C) or (r, c) in seen or grid[r][c] != word[k]:
            return False
        seen.add((r, c))
        found = any(go(x, y, k + 1) for x, y in ((r+1, c), (r-1, c), (r, c+1), (r, c-1)))
        seen.remove((r, c))
        return found
    return any(go(r, c, 0) for r in range(R) for c in range(C))

assert len(permutations([1, 2, 3])) == 6 and permutations([]) == [[]]
assert combination_sum([2, 3, 6, 7], 7) == [[2, 2, 3], [7]]
assert word_in_grid(["ab", "cd"], "abdc") and not word_in_grid(["ab", "cd"], "aba")
```

代表题：Letter Combinations of a Phone Number、Combination Sum III、Subsets、Permutations、Combination Sum、Word Search、N-Queens。

工程上：依赖版本求解、排班这类约束满足问题，基本思路是“选一个、检查约束、失败撤销”，实际求解器会加大量剪枝与启发式。
