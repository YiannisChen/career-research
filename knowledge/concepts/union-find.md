---
slug: union-find
title: Union-Find (Disjoint Set Union)
zh: 并查集
kind: lesson
short: 不断合并分组并查询两个元素是否同组，均摊代价几乎是常数
importance: useful
difficulty: 2
depth: L4
depth_why: 能从空白写出带路径压缩和按大小合并的版本，并用于连通性和最小生成树
prerequisites: [graph-traversal, array-and-linked-list]
related: [shortest-path, topological-sort]
capabilities: [CAP-01]
refs: []
sources:
  - https://docs.scipy.org/doc/scipy/reference/generated/scipy.cluster.hierarchy.DisjointSet.html
checked: 2026-12-27
---

## 是什么

**并查集**（DSU, Disjoint Set Union）维护若干互不相交的集合，支持两个操作：`find(x)` 返回 x 所在组的代表，`union(a, b)` 合并两组。

## 为什么需要

账户系统发现“账户 1 和 2 用同一手机号”“2 和 7 用同一邮箱”……线索不断到来，随时要回答：两个账户是不是同一个人？

## 最简单的办法

把线索当成[图](graph-traversal.md)的边，每次查询做一遍 BFS。

## 它哪里不够

单次查询 O(V+E)。边不断增加、查询穿插其间时反复遍历。另一种办法是给每个元素记组号，查询 O(1)，但合并要改一整组，O(n)。

## 怎么工作

每组组织成一棵树，元素只记父节点，根是代表。合并只需把一个根挂到另一个根下。问题是树可能变成长链，两个优化解决它：

- **按大小合并**：小树挂到大树下，树高保持 O(log n)。
- **路径压缩**：`find` 走过的节点直接改指向根附近，下次更短。

```python
class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n
        self.groups = n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]   # 路径减半
            x = self.parent[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False                 # 原本已连通
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size[b]
        self.groups -= 1
        return True

d = DSU(8)
assert d.union(1, 2) and d.union(2, 7)
assert d.find(1) == d.find(7) and d.find(0) != d.find(1)
assert not d.union(7, 1) and d.groups == 6
print(d.size[d.find(2)])
```

输出 `3`。两个优化一起用时，均摊代价是 O(α(n))，α 是反阿克曼函数，实际规模下不超过 4 左右，可以当常数看。

`union` 返回 `False` 说明这条边两端已经连通，在无向图里就是**成环**。

### 最小生成树（Kruskal）

用最小总长度把所有机房连起来：边从短到长排序，两端还不连通就采用。

```python
def mst(n, edges):                       # (权, a, b)
    parent = list(range(n))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    total = used = 0
    for w, a, b in sorted(edges):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
            total, used = total + w, used + 1
    return total if used == n - 1 else None     # None：连不通

assert mst(4, [(1, 0, 1), (4, 0, 2), (2, 1, 2), (7, 2, 3), (5, 1, 3)]) == 8
assert mst(3, [(1, 0, 1)]) is None and mst(1, []) == 0
```

## 取舍

| | 并查集 | BFS / DFS |
|---|---|---|
| 边不断增加、反复查连通 | 很快 | 每次重走 |
| 删除边 | 不支持（要离线倒序处理或换结构） | 重新遍历即可 |
| 给出具体路径 | 不能 | 能 |
| 有向图可达性 | 不适用 | 适用 |

元素是字符串时，先用字典映射到编号。

## 工业应用

- SciPy 提供现成的 `DisjointSet`（[文档](https://docs.scipy.org/doc/scipy/reference/generated/scipy.cluster.hierarchy.DisjointSet.html)）。
- 实体归并、图像连通区域标记、按相似关系聚类是常见用途。注意错误的一条边会把两大组并到一起且难以撤销，生产中要保留原始线索。

## 理解检查

1. 只按大小合并、不做路径压缩，`find` 最坏多少？
   答：O(log n)，节点每加深一层，所在组至少翻倍。
2. 为什么它判断不了有向图的环？
   答：它忽略方向，两条汇合路径会被当成环。
3. 怎么维护连通块个数？
   答：初始为 n，每次成功合并减一。
4. 迁移：网格里陆地一块块出现，实时输出岛屿数。
   答：新增陆地时组数加一，再与四周陆地 `union`；重复添加要忽略。

## 练习

从空白实现“账户合并”：输入每个账户的邮箱列表，共享任一邮箱的合并，输出排序后的结果。完成标准：链式共享（A-B、B-C）、同名不同人、账户内重复邮箱都正确，结果与 BFS 版本一致。

## 深入：代表题目与工程应用

Number of Provinces、Redundant Connection、Accounts Merge、Graph Valid Tree（付费题：边数为 n−1 且无环）、Min Cost to Connect All Points（最小生成树）、Evaluate Division（带权并查集，也可 DFS）。
