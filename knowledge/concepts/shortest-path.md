---
slug: shortest-path
title: Shortest Path
zh: 最短路
kind: lesson
short: 边带权重时按代价从小到大扩展节点；有负权或跳数限制时要换算法
importance: useful
difficulty: 3
depth: L3
depth_why: 能写对堆版 Dijkstra，说清非负权前提，知道何时用 Bellman-Ford
prerequisites: [graph-traversal, heap]
related: [ip-routing, dynamic-programming, union-find]
capabilities: [CAP-01]
refs: [RES-GEN-02]
sources:
  - https://www.rfc-editor.org/rfc/rfc2328.html
checked: 2026-12-27
---

## 是什么

在带权图里找从起点到其他点的总权重最小的路径。

## 为什么需要

机房 A 到 D：直连链路延迟 100 毫秒；绕行 A→B→C→D 三段各 10 毫秒。[BFS](graph-traversal.md) 按段数会选直连，但绕行才快。

## 最简单的办法

枚举所有路径取最小。

## 它哪里不够

路径数可能指数增长。关键观察：权重**非负**时，当前已知距离最小的未确定点，它的距离不可能再变小（绕别处只会先走得更远）。于是可以逐个确定。

## 怎么工作

### Dijkstra

用[堆](heap.md)取当前距离最小的点，对它的每条出边尝试**松弛（relax）**：经过我到邻居更近就更新。

```python
import heapq

def dijkstra(graph, start):
    dist, parent = {start: 0}, {}
    heap = [(0, start)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                        # 过期条目
        for v, w in graph.get(u, []):
            if w < 0:
                raise ValueError("negative weight")
            if d + w < dist.get(v, float("inf")):
                dist[v], parent[v] = d + w, u
                heapq.heappush(heap, (d + w, v))
    return dist, parent

g = {"A": [("D", 100), ("B", 10)], "B": [("C", 10)], "C": [("D", 10)]}
dist, parent = dijkstra(g, "A")
path = ["D"]
while path[-1] in parent:
    path.append(parent[path[-1]])
print(dist["D"], path[::-1])
assert "Z" not in dist and dijkstra({}, "A")[0] == {"A": 0}
```

输出 `30 ['A', 'B', 'C', 'D']`。堆不支持改优先级，所以同一点可能入堆多次，弹出时丢掉过期的。复杂度 O((V+E) log V)。不在 `dist` 里的点不可达。

### 负权和跳数限制：Bellman-Ford

把所有边松弛一轮，第 k 轮之后得到“最多 k 条边”的最短距离。做 V−1 轮即可；第 V 轮还能变小说明有负环。用来解“最多转机 k 次的最便宜航班”：

```python
def cheapest(n, flights, src, dst, k):       # 最多 k 次中转 = k+1 条边
    inf = float("inf")
    cost = [inf] * n
    cost[src] = 0
    for _ in range(k + 1):
        nxt = cost[:]                        # 只能用上一轮的值
        for u, v, w in flights:
            nxt[v] = min(nxt[v], cost[u] + w)
        cost = nxt
    return -1 if cost[dst] == inf else cost[dst]

f = [(0, 1, 100), (1, 2, 100), (0, 2, 500)]
assert cheapest(3, f, 0, 2, 1) == 200
assert cheapest(3, f, 0, 2, 0) == 500
assert cheapest(3, [], 0, 2, 3) == -1
```

不复制 `cost` 的话，一轮内会连用多条边，跳数限制失效。

## 取舍

| 情况 | 算法 | 代价 |
|---|---|---|
| 权重全相同 | BFS | O(V+E) |
| 权重只有 0 和 1 | 双端队列 BFS | O(V+E) |
| 非负权 | Dijkstra | O((V+E) log V) |
| 有负权、限制边数 | Bellman-Ford | O(V·E) |
| 所有点对，点很少 | Floyd-Warshall | O(V³) |
| 有向无环图 | 按[拓扑序](topological-sort.md)松弛 | O(V+E) |

最小生成树（连通所有点的总边长最小）是另一个问题，见[并查集](union-find.md)；Prim 算法的写法很像 Dijkstra，但堆里比较的是单条边长而不是到起点的总距离。

## 工业应用

- OSPF（Open Shortest Path First）路由协议中，每台路由器根据链路状态数据库用 Dijkstra 算法计算以自己为根的最短路径树（[RFC 2328](https://www.rfc-editor.org/rfc/rfc2328.html)）。见 [IP 与路由](ip-routing.md)。

## 理解检查

1. 负权边为什么让 Dijkstra 出错？
   答：它假设已确定的距离不会再变小，负边能让绕远路反而更短。上面的代码遇到负权直接报错；去掉那个检查，它的“过期条目”写法可能重新处理该点而得到对的结果，但复杂度保证没有了。
2. 所有权重加一个常数消除负权可以吗？
   答：不行，边数多的路径被加得更多，最短路会改变。
3. 要求路径上最大边最小，怎么改？
   答：把 `d + w` 换成 `max(d, w)`。
4. 迁移：可靠性相乘，求从 A 到 D 成功概率最大的路径。
   答：最大堆，距离用乘积（概率在 0 到 1，单调不增）。

## 练习

从空白写“网络延迟时间”：返回信号到达所有节点的时间，有不可达节点返回 −1。完成标准：单节点、不可达、平行边、权重为 0 通过，并与 Bellman-Ford 在随机非负权图上一致。

## 深入：代表题目与工程应用

Network Delay Time、Cheapest Flights Within K Stops、Path With Minimum Effort、Swim in Rising Water。
