---
slug: stack-and-queue
title: Stack and Queue
zh: 栈与队列
kind: lesson
short: 栈后进先出，适合处理嵌套和撤回；队列先进先出，适合按到达顺序处理
importance: core
difficulty: 1
depth: L3
depth_why: 能认出题目里的“最近未完成”和“先来先办”，会用单调栈和 deque
prerequisites: [array-and-linked-list]
related: [recursion-backtracking, graph-traversal, message-queues]
capabilities: [CAP-01]
refs: []
sources:
  - https://github.com/python/cpython/blob/main/Doc/library/collections.rst
checked: 2026-12-27
---

## 是什么

两种**限制了取数顺序**的序列。**栈（stack）**只从一端放和取，后进先出（LIFO, Last In First Out）。**队列（queue）**一端进另一端出，先进先出（FIFO, First In First Out）。

限制听起来是缺点，实际是好处：顺序被固定后，每个操作都能做到 O(1)，代码的意图也一眼可见。

## 为什么需要

编辑器要检查 `{[()]}` 这样的括号是否配对。读到 `)` 时，它应该和**最近一个还没配对的**左括号匹配。打印机收到三个任务，则应该**先到先打**。这两种“下一个处理谁”的规则，反复出现在程序里。

## 最简单的办法

用一个普通列表存所有东西，需要时扫描一遍找出该处理的那个：最后一个没配对的左括号，或等得最久的任务。

## 它哪里不够

每次都扫描是 O(n)，整体 O(n²)。其实不用找：如果只按一种顺序进出，“该处理的那个”永远在固定的一端。

## 怎么工作

### 栈：嵌套结构

```python
def balanced(s):
    pairs, stack = {")": "(", "]": "[", "}": "{"}, []
    for ch in s:
        if ch in "([{":
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
    return not stack

print(balanced("{[()]}"), balanced("([)]"), balanced("(("))
```

输出 `True False False`。三种失败各对应一行：没有可配的、配错了、有剩下的。

函数调用本身就是栈：进入函数压一帧，返回时弹出。所以[递归](recursion-backtracking.md)总能改写成“自己维护一个栈”的循环。

### 队列：按到达顺序

用 Python 的 `list` 当队列，`pop(0)` 要把后面所有元素前移，是 O(n)。用 `collections.deque`（double-ended queue，两端都能进出），两端操作都是 O(1) 量级（[文档](https://github.com/python/cpython/blob/main/Doc/library/collections.rst)）。

定长队列常用**环形缓冲区**实现：一个固定数组加读写两个下标，走到末尾绕回开头（`i = (i + 1) % cap`），没有搬动也没有新分配。`deque(maxlen=N)` 提供类似行为：满了自动丢掉另一端最旧的。

队列是[广度优先遍历](graph-traversal.md)的核心：先发现的节点先展开，于是按距离一层层推进。

### 单调栈：丢掉不再有用的元素

问题：给一组每日价格，求每一天要等几天才出现更高价。

暴力做法对每天向后扫，O(n²)。观察：从左到右读，还没等到更高价的那些天，价格从栈底到栈顶一定不会上升。新价格来了，就把栈顶所有比它低的日子“结算”掉。

```python
def wait_days(prices):
    ans, stack = [0] * len(prices), []     # 栈里放下标
    for i, p in enumerate(prices):
        while stack and prices[stack[-1]] < p:
            j = stack.pop()
            ans[j] = i - j
        stack.append(i)
    return ans

print(wait_days([73, 74, 75, 71, 69, 72, 76, 73]))
```

输出 `[1, 1, 4, 2, 1, 1, 0, 0]`。虽然有嵌套的 `while`，每个下标最多进栈一次、出栈一次，总共 O(n)。

### 怎样认出该用哪一个

读题时留意“下一个该处理谁”：

- “最近的、还没结束的那个”：嵌套的括号、标签、函数调用、撤销操作。用栈。
- “左边或右边第一个比它大或小的元素”：单调栈。
- “按发现顺序一层层扩展”或“公平排队”：队列。
- “滑动窗口里的最大值”：**单调双端队列**。队尾放新下标前，弹掉所有不比它大的旧下标（它们再也不可能是最大值）；队头过期时弹出。队头永远是当前最大值。

```python
from collections import deque

def window_max(a, k):
    q, out = deque(), []
    for i, x in enumerate(a):
        while q and a[q[-1]] <= x:
            q.pop()
        q.append(i)
        if q[0] <= i - k:
            q.popleft()
        if i >= k - 1:
            out.append(a[q[0]])
    return out

print(window_max([1, 3, -1, -3, 5, 3, 6, 7], 3))
```

输出 `[3, 3, 5, 5, 6, 7]`。和单调栈一样，每个下标最多进出一次，总共 O(n)。

## 取舍

| 结构 | 取谁 | Python 写法 | 典型用途 |
|---|---|---|---|
| 栈 | 最近放入的 | `list` 的 `append` / `pop` | 括号、撤销、深度优先 |
| 队列 | 最早放入的 | `deque` 的 `append` / `popleft` | 广度优先、任务排队 |
| [优先队列](heap.md) | 优先级最高的 | `heapq` | 调度、Top-K |

无界队列有一个隐藏风险：生产比消费快时它会一直长，直到内存耗尽。实际系统要给上限，并决定满了之后阻塞、丢弃还是拒绝（见[限流与背压](rate-limiting.md)）。

## 工业应用

进程内的队列只在一个进程里有效，进程崩溃就丢。跨服务、需要持久化和重试时用[消息队列](message-queues.md)，它保留了“排队”的思想，多解决了可靠性问题。

## 理解检查

1. 为什么括号匹配用栈而不是只数左右括号个数？
   答：计数不能发现交错，如 `([)]` 个数都对但顺序错。
2. 用两个栈怎么实现队列？
   答：进队压入栈 A；出队时若栈 B 空，把 A 全部倒进 B 再弹。每个元素最多搬一次，均摊 O(1)。
3. 上面的单调栈里有两层循环，为什么不是 O(n²)？
   答：`while` 每执行一次就弹出一个元素，全程最多弹 n 次。
4. 迁移：浏览器的后退和前进按钮怎么做？
   答：两个栈。后退时把当前页压入“前进栈”并从“后退栈”弹出；访问新页面时清空前进栈。

## 练习

实现一个支持 `+ - * /` 和括号的表达式求值器。完成标准：能说出两个栈（数字、运算符）各自何时弹出，并通过含优先级和嵌套括号的测试。
