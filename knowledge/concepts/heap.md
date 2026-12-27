---
slug: heap
title: Heap and Priority Queue
zh: 堆与优先队列
kind: lesson
short: 一棵用数组存的完全二叉树，父节点总不大于子节点，随时能快速取出最小值
importance: core
difficulty: 2
depth: L3
depth_why: 能说明上浮下沉和建堆代价，能用 heapq 解 Top-K、合并、调度类问题
prerequisites: [array-and-linked-list]
related: [binary-search-tree, graph-traversal, cpu-scheduling]
capabilities: [CAP-01]
refs: [RES-GEN-02]
sources:
  - https://github.com/python/cpython/blob/main/Doc/library/heapq.rst
  - https://github.com/python/cpython/blob/main/Lib/heapq.py
checked: 2026-12-27
---

## 是什么

**优先队列（priority queue）**是一种接口：随时放入元素，随时取出优先级最高的那个。**堆（heap）**是它最常用的实现。这里的堆和内存里的“堆”（见[栈、堆与垃圾回收](stack-heap-gc.md)）只是同名。

## 为什么需要

任务系统里不断有任务到达，每个带一个截止时间。工作线程空闲时，要取**最早截止**的那个。普通[队列](stack-and-queue.md)按到达顺序出，不行。

## 最简单的办法

| 做法 | 放入 | 取最小 |
|---|---|---|
| 无序列表，取时扫一遍 | O(1) | O(n) |
| 保持有序的列表 | O(n) | O(1) |

## 它哪里不够

总有一边是 O(n)。有 10 万个待办任务时，每次操作都碰全部数据。注意需求很窄：只要**最小值**，并不需要全部有序。放宽到“部分有序”，两个操作都能做到 O(log n)。

## 怎么工作

规则（最小堆）：每个节点都 ≤ 它的孩子。于是根是最小值；兄弟之间没有顺序要求。

树的形状固定为**完全二叉树**（除最后一层外全满，最后一层靠左），所以可以直接存进[数组](array-and-linked-list.md)，不用指针：下标 i 的孩子是 `2i+1` 和 `2i+2`，父亲是 `(i-1)//2`。

```mermaid
flowchart TB
  A["0: 2"] --> B["1: 5"]
  A --> C["2: 3"]
  B --> D["3: 9"]
  B --> E["4: 6"]
  C --> F["5: 8"]
```

- **放入**：放到数组末尾，比父亲小就交换，一路**上浮**。
- **取最小**：拿走根，把末尾元素移到根，和较小的孩子交换，一路**下沉**。

树高约 log₂n，两者都是 O(log n)。

```python
def push(h, x):
    h.append(x)
    i = len(h) - 1
    while i and h[(i - 1) // 2] > h[i]:
        p = (i - 1) // 2
        h[i], h[p] = h[p], h[i]
        i = p

def pop(h):
    top, last = h[0], h.pop()
    if h:
        h[0], i = last, 0
        while True:
            c = 2 * i + 1
            if c >= len(h):
                break
            if c + 1 < len(h) and h[c + 1] < h[c]:
                c += 1
            if h[i] <= h[c]:
                break
            h[i], h[c] = h[c], h[i]
            i = c
    return top

h = []
for x in [9, 5, 8, 2, 6, 3]:
    push(h, x)
print([pop(h) for _ in range(6)])
```

输出 `[2, 3, 5, 6, 8, 9]`。

### 建堆是 O(n)

已有 n 个元素时，从最后一个非叶节点往前逐个下沉即可。直觉：一半节点是叶子不用动，四分之一最多下沉一层，只有极少数走完全高，加起来是 O(n)，比逐个放入的 O(n log n) 好。

### Top-K

从 1,000 万个分数里找最大的 10 个：维护大小为 10 的**最小**堆，堆顶是当前第 10 名。新分数比堆顶大就替换它。时间 O(n log k)，内存只要 O(k)，数据可以是流式的。

```python
import heapq

def top_k(stream, k):
    h = []
    for x in stream:
        if len(h) < k:
            heapq.heappush(h, x)
        elif x > h[0]:
            heapq.heapreplace(h, x)
    return sorted(h, reverse=True)

print(top_k((i * 7919 % 10007 for i in range(10000)), 3))
```

输出 `[10006, 10005, 10004]`。

### 带数据和改优先级

堆里放 `(优先级, 序号, 任务)`：序号保证同优先级按到达顺序出，也避免比较任务对象时报错。堆不支持高效地找到中间某个元素，常见办法是**惰性删除**：标记作废，弹出时跳过。

### 走一遍放入和取出

堆数组 `[2, 5, 3, 9, 6, 8]` 放入 1：先接在末尾，下标 6，父亲是下标 2 的 3，1 更小，交换；现在在下标 2，父亲是根 2，再交换。结果 `[1, 5, 2, 9, 6, 8, 3]`，只动了一条从叶到根的路径。

取出根时不能直接让某个孩子顶上来，否则数组中间会出现空洞，完全二叉树的形状就坏了。把末尾元素搬到根，形状保持完整，之后只需修复大小关系。下沉时必须和**较小的**孩子交换：换上来的那个要同时不大于另一个孩子。

## 取舍

| | 堆 | [平衡树](balanced-bst.md) |
|---|---|---|
| 取最小 | 看一眼 O(1)，删除 O(log n) | O(log n) |
| 按任意键查找、范围查询 | 不支持 | 支持 |
| 内存 | 紧凑数组 | 节点加指针 |

需要全部有序输出时，堆排序可以，但通常直接 `sort`。

## 工业应用

- Python 的 [`heapq`](https://github.com/python/cpython/blob/main/Doc/library/heapq.rst) 在列表上实现最小堆，文档还给了优先队列、合并多路有序流、用两个堆求流式中位数的写法。实现很短，值得读：[`heapq.py`](https://github.com/python/cpython/blob/main/Lib/heapq.py)。
- Dijkstra 最短路径靠它取下一个最近的点（见[最短路](shortest-path.md)）。
- 定时器、任务调度和外部排序的多路归并都是同一模式。

## 理解检查

1. 堆数组是有序的吗？
   答：不是。只保证父不大于子，兄弟和表亲之间无序。
2. 找最大的 K 个为什么用最小堆？
   答：要随时淘汰候选中最小的那个，它就在堆顶。
3. `heapq` 的 `heappush`、`heappop` 是最小堆，怎么当最大堆用？
   答：数值取负放入，取出再取负。（Python 3.14 起另有 `heappush_max` 等最大堆函数。）
4. 迁移：合并 100 个已排序的日志文件成一个，怎么做？
   答：堆里放每个文件当前最小行，弹出后从同一文件补一行。总代价 O(N log 100)，内存很小。

## 练习

用 `heapq` 实现支持添加、取消、取最早到期的定时器队列。完成标准：同一到期时间按添加顺序返回；取消用惰性删除，且能说出它的内存问题。

## 深入：代表题目与工程应用

| 题目 | 要点 |
|---|---|
| Kth Largest Element in an Array | 大小为 k 的最小堆 |
| Smallest Number in Infinite Set | 堆加集合防重复 |
| Maximum Subsequence Score | 按一个维度排序，堆维护另一维的前 k 大 |
| Total Cost to Hire K Workers | 两端各一个堆 |
| Merge k Sorted Lists | 堆里放各路当前元素 |
| Find Median from Data Stream | 大顶堆和小顶堆各一半 |

工程上：定时器队列按到期时间出堆；多个有序段的归并（见 [LSM Tree](lsm-tree.md)）；带优先级的任务调度。
