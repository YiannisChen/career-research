---
slug: python-dsa-patterns
title: DSA Patterns in Python
zh: 刷题里的 Python 实现模式
kind: guide
short: 链表、树、图搜索、堆、Trie、并查集和缓存在 Python 里的标准写法与容易写错的地方
importance: core
difficulty: 2
depth: L4
depth_why: 能从空文件写出每个模板，说出为什么这样写以及递归深度和复杂度的限制
prerequisites: [python-composition]
related: [graph-traversal, binary-tree-traversal, trie, union-find, heap]
capabilities: [CAP-01]
refs: []
sources:
  - https://docs.python.org/3/library/collections.html
  - https://docs.python.org/3/library/heapq.html
  - https://docs.python.org/3/library/functools.html
checked: 2026-12-28
---

这页只讲**在 Python 里怎么写**。算法为什么成立，看各节链接的知识点。建议每个模板先读、盖住、从空文件重写。

## 链表：dummy 节点与多重赋值

场景：删节点、合并、反转。见[数组与链表](array-and-linked-list.md)。

```python
from dataclasses import dataclass
from typing import Optional

@dataclass(eq=False)                     # 按身份比较，可放进 set
class Node:
    val: int
    next: Optional["Node"] = None

def build(xs):
    dummy = tail = Node(0)
    for x in xs:
        tail.next = tail = Node(x)       # 从左到右赋值：先接上，再移动
    return dummy.next

def values(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out

def remove(head, target):
    dummy = prev = Node(0, head)         # 删头节点不用特判
    while prev.next:
        if prev.next.val == target:
            prev.next = prev.next.next
        else:
            prev = prev.next
    return dummy.next

def middle(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    return slow

assert values(remove(build([1, 2, 1, 3]), 1)) == [2, 3]
assert middle(build([1, 2, 3, 4])).val == 3
```

常见错误：先改 `curr.next` 再想找原来的下一个；删除后 `prev` 也往前走，会漏掉连续的目标。

## 树：递归返回值与显式栈

见[二叉树遍历](binary-tree-traversal.md)。递归题先定义“这个函数对一棵子树返回什么”。

```python
from collections import deque

class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right

root = TreeNode(2, TreeNode(1), TreeNode(4, TreeNode(3)))

def depth(node):
    return 0 if node is None else 1 + max(depth(node.left), depth(node.right))

def diameter(root):
    best = 0
    def height(node):
        nonlocal best                    # 返回值是高度，答案另外记
        if node is None:
            return 0
        l, r = height(node.left), height(node.right)
        best = max(best, l + r)
        return 1 + max(l, r)
    height(root)
    return best

def inorder(root):
    stack, node, out = [], root, []
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        out.append(node.val)
        node = node.right
    return out

def levels(root):
    q, out = deque([root] if root else []), []
    while q:
        level = []
        for _ in range(len(q)):          # 进循环时的长度就是这一层
            node = q.popleft()
            level.append(node.val)
            q.extend(c for c in (node.left, node.right) if c)
        out.append(level)
    return out

assert depth(root) == 3 and diameter(root) == 3
assert inorder(root) == [1, 2, 3, 4]
assert levels(root) == [[2], [1, 4], [3]]
```

常见错误：忘写 `nonlocal` 得到 `UnboundLocalError`；默认递归上限约 1000 层，退化成链的树要改用显式栈。

## 图与网格：BFS 和 DFS

见[图遍历](graph-traversal.md)。无权最短步数用 BFS。

```python
from collections import deque

def shortest(grid, start, goal):
    rows, cols = len(grid), len(grid[0])
    q, seen = deque([(start, 0)]), {start}
    while q:
        (r, c), dist = q.popleft()
        if (r, c) == goal:
            return dist
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in seen:
                seen.add((nr, nc))       # 入队时标记
                q.append(((nr, nc), dist + 1))
    return -1

assert shortest(["..#", ".##", "..."], (0, 0), (2, 2)) == 4

def reachable(graph, start):
    seen, stack = set(), [start]
    while stack:
        node = stack.pop()
        if node not in seen:
            seen.add(node)
            stack.extend(graph.get(node, []))
    return seen

assert reachable({1: [2], 2: [3, 1]}, 1) == {1, 2, 3}
```

回溯时，路径是同一个列表，保存答案要复制：

```python
def subsets(nums):
    out, path = [], []
    def go(i):
        if i == len(nums):
            out.append(path[:])          # 不复制的话，最后全是空列表
            return
        go(i + 1)
        path.append(nums[i])
        go(i + 1)
        path.pop()                       # 撤销选择
    go(0)
    return out

assert sorted(subsets([1, 2])) == [[], [1], [1, 2], [2]]
```

## 堆：Top K、多路合并、Dijkstra

见[堆](heap.md)和[最短路](shortest-path.md)。

```python
import heapq
from collections import Counter

def top_k(words, k):
    return heapq.nsmallest(k, Counter(words).items(), key=lambda kv: (-kv[1], kv[0]))

def merge(lists):
    h = [(xs[0], i, 0) for i, xs in enumerate(lists) if xs]
    heapq.heapify(h)
    out = []
    while h:
        x, i, j = heapq.heappop(h)
        out.append(x)
        if j + 1 < len(lists[i]):
            heapq.heappush(h, (lists[i][j + 1], i, j + 1))
    return out

def dijkstra(graph, src):
    dist, h = {src: 0}, [(0, src)]
    while h:
        d, u = heapq.heappop(h)
        if d > dist[u]:
            continue                     # 过时的记录
        for v, w in graph.get(u, []):
            if d + w < dist.get(v, float("inf")):
                dist[v] = d + w
                heapq.heappush(h, (d + w, v))
    return dist

assert top_k(["b", "a", "b", "c", "a"], 2) == [("a", 2), ("b", 2)]
assert merge([[1, 4], [], [2, 3]]) == [1, 2, 3, 4]
assert dijkstra({"a": [("b", 4), ("c", 1)], "c": [("b", 2)]}, "a")["b"] == 3
```

常见错误：Dijkstra 用在负权边上结果不保证正确；大数据里为取前 k 个把全部排序。

## Trie：用嵌套字典

见 [Trie](trie.md)。

```python
class Trie:
    END = "$"
    def __init__(self):
        self.root = {}

    def add(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node[self.END] = True

    def _walk(self, s):
        node = self.root
        for ch in s:
            node = node.get(ch)
            if node is None:
                return None
        return node

    def has(self, word):
        node = self._walk(word)
        return node is not None and self.END in node

    def prefix(self, p):
        return self._walk(p) is not None

t = Trie()
t.add("card")
assert t.has("card") and not t.has("car") and t.prefix("car")
```

常见错误：写 `if not node` 判断走不下去（空字典也是假，要 `is None`）；词里可能含结束标记字符时换一个不冲突的键。

## 并查集与拓扑排序

见[并查集](union-find.md)、[拓扑排序](topological-sort.md)。

```python
from collections import deque, defaultdict

parent = {}
def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]    # 路径压缩（隔代）
        x = parent[x]
    return x

def union(a, b):
    ra, rb = find(a), find(b)
    if ra == rb:
        return False                     # 本来就连通：这条边成环
    parent[ra] = rb
    return True

assert union(1, 2) and union(2, 3) and not union(1, 3)

def topo(n, deps):                       # deps: (先做, 后做)
    graph, indeg = defaultdict(list), [0] * n
    for a, b in deps:
        graph[a].append(b)
        indeg[b] += 1
    q = deque(i for i in range(n) if indeg[i] == 0)
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in graph[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return order if len(order) == n else None   # None 表示有环

assert topo(3, [(0, 1), (1, 2)]) == [0, 1, 2] and topo(2, [(0, 1), (1, 0)]) is None
```

生产实现会按大小或秩合并；上面省略了。

## 记忆化与 LRU

```python
from functools import lru_cache
from collections import OrderedDict

@lru_cache(maxsize=None)
def ways(n):
    return 1 if n <= 1 else ways(n - 1) + ways(n - 2)
assert ways(30) == 1346269

class LRU:
    def __init__(self, cap):
        self.cap, self.data = cap, OrderedDict()
    def get(self, k):
        if k not in self.data:
            return -1
        self.data.move_to_end(k)
        return self.data[k]
    def put(self, k, v):
        self.data[k] = v
        self.data.move_to_end(k)
        if len(self.data) > self.cap:
            self.data.popitem(last=False)

c = LRU(2)
c.put(1, 1); c.put(2, 2); c.get(1); c.put(3, 3)
assert (c.get(2), c.get(1), c.get(3)) == (-1, 1, 3)
```

`lru_cache` 的参数必须可哈希，列表要转成元组。面试常要求不用 `OrderedDict`，自己用字典加双向链表实现，见 [LRU Cache](lru-cache.md)。

## 理解检查

1. BFS 为什么入队时就标记访问过，而不是出队时？
   答：否则同一节点会被多个邻居重复入队，队列膨胀。
2. `out.append(path)` 和 `out.append(path[:])` 在回溯里差在哪？
   答：前者存同一个列表的引用，之后的 `pop` 会改掉已存的答案。
3. （换场景）判断一组课程依赖能否全部修完，用哪个模板？
   答：拓扑排序，结果长度小于课程数说明有环。
4. 一棵 10 万层的链状树，递归求深度会怎样？
   答：超过递归上限报 `RecursionError`，改用显式栈或 BFS。

## 练习

不看本页，从空文件写网格 BFS、拓扑排序、Trie 三个模板并各配 3 个断言。完成标准：空输入、不可达、有环三种情况都有断言。下一步：[代码面试](coding-interview.md)。
