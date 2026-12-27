---
slug: graph-traversal
title: Graph Traversal
zh: 图与遍历
kind: lesson
short: 用点和边表示关系；广度优先按距离一层层找，深度优先一条路走到底再回退
importance: core
difficulty: 2
depth: L3
depth_why: 能把题目建成图，写对 BFS 和 DFS，知道何时要拓扑排序或 Dijkstra
prerequisites: [stack-and-queue, recursion-backtracking, hash-table]
related: [topological-sort, shortest-path, union-find]
capabilities: [CAP-01]
refs: [RES-GEN-02]
sources:
  - https://github.com/python/cpython/blob/main/Doc/library/graphlib.rst
checked: 2026-12-27
---

## 是什么

**图（graph）**由点（vertex）和边（edge）组成。边可以有方向，可以带权重。**遍历**是从某点出发，把能到达的点都访问一遍。

## 为什么需要

构建系统里有模块 `app → api → db`、`app → ui`：箭头表示“依赖”。要回答：改了 `db` 哪些要重新构建？按什么顺序构建？有没有循环依赖？树处理不了，因为一个模块可以被多个模块依赖。

## 最简单的办法

从起点出发，递归地访问每个邻居。

## 它哪里不够

图里可能有环（A→B→A），递归永远不停；即使无环，同一个点也会从多条路径被反复访问，次数可能指数增长。必须记住**访问过谁**。

## 怎么工作

### 表示

常用**邻接表**：字典，键是点，值是邻居列表。空间 O(V+E)。邻接矩阵占 O(V²)，只适合稠密小图。很多题目没直接给图：网格里的格子、单词变换的每一步，都可以当作点。

### BFS：广度优先（Breadth-First Search）

用队列。先发现的先展开，于是按“离起点几条边”一层层向外。**无权图上第一次到达某点的路径就是最短的。**

```python
from collections import deque

def shortest_path(graph, start, goal):
    parent, q = {start: None}, deque([start])
    while q:
        u = q.popleft()
        if u == goal:
            path = []
            while u is not None:
                path.append(u)
                u = parent[u]
            return path[::-1]
        for v in graph.get(u, []):
            if v not in parent:        # 入队时就标记
                parent[v] = u
                q.append(v)
    return None

g = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": ["A", "E"]}
print(shortest_path(g, "A", "E"), shortest_path(g, "E", "A"))
```

输出 `['A', 'B', 'D', 'E'] None`。入队时就标记很关键，出队时才标记会让同一个点重复入队。

### DFS：深度优先（Depth-First Search）

递归或显式[栈](stack-and-queue.md)，沿一条路走到底再回头。适合连通分量、判环、枚举路径。

有向图判环需要三种状态：没访问、**正在当前路径上**、已完成。走到“正在路径上”的点才说明有环；走到已完成的点只是两条路汇合。

```python
def has_cycle(graph):
    state = {}                      # 1 进行中，2 已完成
    def visit(u):
        if state.get(u) == 1:
            return True
        if state.get(u) == 2:
            return False
        state[u] = 1
        if any(visit(v) for v in graph.get(u, [])):
            return True
        state[u] = 2
        return False
    return any(visit(u) for u in graph)

print(has_cycle({"a": ["b", "c"], "b": ["c"]}), has_cycle({"a": ["b"], "b": ["a"]}))
```

输出 `False True`。

### 依赖顺序和带权最短路

两个常见的延伸各有一页：按依赖关系排出执行顺序见[拓扑排序](topological-sort.md)；边带有不同耗时时，BFS 的“边数最少”不再等于“总耗时最少”，见[最短路](shortest-path.md)。

### 网格就是图

很多题不给邻接表。网格里每个格子是一个点，上下左右相邻且可走的格子之间有边，需要时现算邻居即可。下面从所有腐烂的橙子**同时**出发做 BFS（多源 BFS），求全部烂掉要几分钟。

```python
from collections import deque

def minutes(grid):
    R, C = len(grid), len(grid[0])
    q = deque((r, c, 0) for r in range(R) for c in range(C) if grid[r][c] == 2)
    fresh = sum(row.count(1) for row in grid)
    last = 0
    while q:
        r, c, t = q.popleft()
        last = t
        for x, y in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= x < R and 0 <= y < C and grid[x][y] == 1:
                grid[x][y] = 2
                fresh -= 1
                q.append((x, y, t + 1))
    return last if fresh == 0 else -1

print(minutes([[2, 1, 1], [1, 1, 0], [0, 1, 1]]))
```

输出 `4`。如果对每个腐烂橙子分别做一次 BFS 再取最小，代价要乘上源点个数；把它们一起放进初始队列就行。

## 取舍

| 问题 | 选择 |
|---|---|
| 无权最短步数 | BFS |
| 能否到达、连通块、判环 | DFS 或 BFS 都可 |
| 依赖顺序 | 拓扑排序 |
| 非负权最短路 | Dijkstra |

递归 DFS 简单但受递归深度限制；BFS 的队列在宽图上很占内存。

## 工业应用

- Python 标准库的 [`graphlib.TopologicalSorter`](https://github.com/python/cpython/blob/main/Doc/library/graphlib.rst) 做依赖排序，还支持按“就绪批次”并行执行。
- 数据库检测[死锁](os-deadlock.md)可以看成在“谁等谁”的图上找环（[锁](locks.md)页）。
- 垃圾回收从根出发标记可达对象，就是图遍历。

## 理解检查

1. 为什么 BFS 能得到无权图最短路径？
   答：队列保证距离为 d 的点全部在距离 d+1 的点之前处理。
2. DFS 判环只用一个 visited 集合，会错在哪里？
   答：两条路汇合到同一点会被误判成环。
3. 网格迷宫里求最少步数，点和边是什么？
   答：可走的格子是点，相邻可走格子之间有边，用 BFS。
4. 迁移：多个微服务启动时有依赖，怎样尽量并行启动？
   答：拓扑排序，每轮启动所有依赖已就绪的服务；出现环则报错。

## 练习

“岛屿数量”和“课程表”各写一版 BFS 和 DFS。完成标准：能说出两题的点和边各是什么，并处理空图、不连通图。

## 深入：代表题目与工程应用

| 题目 | 点和边 |
|---|---|
| Keys and Rooms | 房间；钥匙指向的房间 |
| Number of Provinces | 城市；直接相连 |
| Reorder Routes to Make All Paths Lead to the City Zero | 按无向图遍历，同时记原方向 |
| Evaluate Division | 变量；带比值的双向边 |
| Nearest Exit from Entrance in Maze、Rotting Oranges | 网格；BFS |
| Clone Graph | 哈希表记旧节点到新节点 |

工程上：依赖分析（改一个模块影响谁）是在反向边上遍历；权限系统里“用户经由组能访问什么”是可达性问题。
