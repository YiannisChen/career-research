---
slug: topological-sort
title: Topological Sort
zh: 拓扑排序
kind: lesson
short: 把有依赖关系的任务排成一个每项都在其依赖之后的顺序，排不出来就说明有环
importance: core
difficulty: 2
depth: L4
depth_why: 能从空白写 Kahn 算法，处理环、孤立点和重复边，并能分批并行
prerequisites: [graph-traversal]
related: [os-deadlock, ci-cd, infrastructure-as-code]
capabilities: [CAP-01]
refs: []
sources:
  - https://github.com/python/cpython/blob/main/Doc/library/graphlib.rst
  - https://developer.hashicorp.com/terraform/internals/graph
checked: 2026-12-27
---

## 是什么

给一个**有向无环图（DAG, Directed Acyclic Graph）**的点排序，使每条边 `u → v`（u 必须先完成）里 u 排在 v 前面。顺序通常不唯一。

## 为什么需要

部署 6 个资源：网络、子网、数据库、应用、负载均衡、DNS 记录。子网要等网络，应用要等数据库和子网。按什么顺序建？哪些能同时建？

## 最简单的办法

反复扫全部任务，挑出依赖都已完成的执行，直到做完。

## 它哪里不够

每轮扫全部点和边，链状依赖时要 V 轮，约 O(V·(V+E))。如果有循环依赖，还会一轮什么也挑不出来，需要专门发现。

## 怎么工作

### Kahn 算法

给每个点记**入度**（还有几个依赖没完成）。入度为 0 的放进队列；完成一个，就把它指向的点入度减一，减到 0 入队。只有受影响的点被更新，O(V+E)。

```python
def topo_levels(nodes, edges):          # edges: (先, 后)
    indeg = {n: 0 for n in nodes}
    nxt = {n: set() for n in nodes}
    for u, v in edges:
        if v not in nxt[u]:             # 重复边只算一次
            nxt[u].add(v)
            indeg[v] += 1
    ready = sorted(n for n in nodes if indeg[n] == 0)
    levels = []
    while ready:
        levels.append(ready)
        later = []
        for u in ready:
            for v in nxt[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    later.append(v)
        ready = sorted(later)
    if sum(map(len, levels)) != len(indeg):
        raise ValueError("cycle: " + ",".join(sorted(n for n in indeg if indeg[n])))
    return levels

edges = [("net", "subnet"), ("net", "db"), ("subnet", "app"), ("db", "app"), ("app", "lb"), ("lb", "dns")]
nodes = {x for e in edges for x in e}
print(topo_levels(nodes, edges))
assert topo_levels({"a"}, []) == [["a"]] and topo_levels(set(), []) == []
try:
    topo_levels({"a", "b", "c"}, [("a", "b"), ("b", "a")])
    raise AssertionError("must fail")
except ValueError as e:
    assert str(e) == "cycle: a,b"
```

输出 `[['net'], ['db', 'subnet'], ['app'], ['lb'], ['dns']]`。同一层内互不依赖，可以并行。剩下入度大于 0 的点包括环上的点**和环的下游**，报错时别把它们都说成在环上。

排序用 `sorted` 是为了结果可复现。要“字典序最小的拓扑序”，把就绪集合换成[堆](heap.md)。

### 另一种写法：DFS

[DFS](graph-traversal.md) 中一个点的所有后继都处理完后才记录它，最后把记录倒过来。三色标记发现环。优点是能方便地输出环的路径，缺点是递归深度受限。

### 标准库

```python
from graphlib import TopologicalSorter, CycleError

deps = {"app": {"subnet", "db"}, "subnet": {"net"}, "db": {"net"}}   # 键依赖值
order = list(TopologicalSorter(deps).static_order())
assert order[0] == "net" and order[-1] == "app"
try:
    list(TopologicalSorter({"a": {"b"}, "b": {"a"}}).static_order())
    raise AssertionError("must fail")
except CycleError:
    pass
```

注意 `graphlib` 传的是“点 → 它的前置”，和很多题目的边方向相反。它还提供 `prepare` / `get_ready` / `done`，任务一完成就放出新的就绪项，不必等整层结束（[文档](https://github.com/python/cpython/blob/main/Doc/library/graphlib.rst)）。

## 取舍

按层执行简单，但一层里最慢的任务拖住下一层；事件驱动（完成即解锁）更快，要处理并发上限和失败传播：某任务失败时，它的所有下游应标记为跳过。

## 工业应用

- Terraform 用资源依赖构成图，校验无环后并行遍历：一个节点的依赖都走完就可以处理它，默认最多并发 10 个（[文档](https://developer.hashicorp.com/terraform/internals/graph)）。见[基础设施即代码](infrastructure-as-code.md)。
- 构建系统、[CI/CD](ci-cd.md) 的 job 依赖、课程先修关系是同一问题。

## 理解检查

1. 怎样知道图里有环？
   答：Kahn 结束时输出的点数少于总点数。
2. 同一张图的拓扑序唯一的条件是什么？
   答：每一步就绪集合都恰好只有一个点。
3. 重复边不去重会怎样？
   答：若入度按边加、邻接用集合删，入度减不到 0，会误报有环。两边处理要一致。
4. 迁移：包管理器安装依赖，怎样求最短总时间（无限并行，各任务耗时已知）？
   答：按拓扑序算每个任务的最早完成时间 = 自身耗时 + 依赖中最晚完成时间，取最大值。

## 练习

从空白实现一个任务执行器：给依赖和每个任务的函数，按顺序执行，某任务抛异常时跳过全部下游、继续其他分支，返回每个任务的状态。完成标准：覆盖环（执行任何任务之前就报错）、引用不存在的依赖、菱形依赖只执行一次、失败传播四类用例。

## 深入：代表题目与工程应用

Course Schedule、Course Schedule II、Minimum Height Trees（从叶子一层层剥）、Alien Dictionary（付费题：从相邻单词推边，注意前缀反例）。
