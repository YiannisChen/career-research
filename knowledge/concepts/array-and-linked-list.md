---
slug: array-and-linked-list
title: Array and Linked List
zh: 数组与链表
kind: lesson
short: 数组用连续内存换来按下标直接访问，链表用指针换来在已知位置增删不搬数据
importance: core
difficulty: 1
depth: L3
depth_why: 能说清两者各操作的代价和原因，能不出错地反转链表、处理头节点
prerequisites: [complexity-analysis]
related: [stack-and-queue, hash-table, lru-cache]
capabilities: [CAP-01]
refs: []
sources:
  - https://github.com/python/cpython/blob/main/Objects/listobject.c
  - https://github.com/python/cpython/blob/main/Doc/library/collections.rst
checked: 2026-12-27
---

## 是什么

两种把一串元素放进内存的方式。**数组（array）**：元素挨着放。**链表（linked list）**：元素散放，每个节点记着下一个在哪。

## 为什么需要

几乎所有结构都建在这两种摆法上。摆法决定了哪种操作便宜：一个播放列表，是经常“跳到第 500 首”，还是经常“在当前这首后面插一首”？答案不同，该用的结构就不同。

## 最简单的办法

开一块刚好够大的连续内存放元素。第 i 个元素的地址是 `起点 + i × 元素大小`，一次乘加就能算出来，所以按下标访问是 O(1)。

## 它哪里不够

- **长度固定。** 满了之后后面的内存可能被别人占着，没法原地变长。
- **中间插入要搬家。** 在 100 万个元素的开头插一个，后面 100 万个都要挪一格。

两个毛病，各有一种解法。

## 怎么工作

### 动态数组：解决长度固定

满了就申请一块更大的，把旧元素复制过去。关键在“大多少”。

```python
def total_copies(n, grow):
    cap, size, copies = 1, 0, 0
    for _ in range(n):
        if size == cap:
            copies += size      # 搬到新空间
            cap = grow(cap)
        size += 1
    return copies

print("每次加 1：", total_copies(1000, lambda c: c + 1))
print("每次翻倍：", total_copies(1000, lambda c: c * 2))
```

输出依次是 `499500` 和 `1023`。每次只加 1，插 n 个元素共复制 O(n²) 次。按比例扩大就不同：翻倍时总复制量是 1+2+4+…，不超过约 2n；换成别的固定比例，总量仍是 O(n)，只是常数不同。摊到每次 `append` 是 O(1)。这就是**均摊**（见[复杂度分析](complexity-analysis.md)）。代价是有一部分空间暂时闲着。

Python 的 `list` 是动态数组。它按比例多申请，但比例比翻倍温和（[源码注释](https://github.com/python/cpython/blob/main/Objects/listobject.c)）。它存的是对象引用，对象本身在别处（见[对象、名字与可变性](python-data-model.md)）。

### 链表：解决搬家

```mermaid
flowchart TB
  H["head"] --> A["A | next"]
  A --> B["B | next"]
  B --> C["C | None"]
```

在 A 后面插入 X，只改两个指针：`X.next = A.next`，再 `A.next = X`。顺序不能反，先改 `A.next` 就丢掉了 B 之后的整条链。

删除节点要改**前一个**节点的 `next`。单链表里找前一个得从头走，所以需要随手删除任意节点时用**双向链表**（每个节点还有 `prev`），[LRU Cache](lru-cache.md) 就靠它。

头节点没有前驱，容易写出特殊分支。常用技巧是放一个不存数据的**哨兵节点（dummy / sentinel）**在最前面，让每个真实节点都有前驱。

### 反转链表

这是指针操作的基本功：三个变量，一次遍历。

```python
class Node:
    def __init__(self, val, next=None):
        self.val, self.next = val, next

def reverse(head):
    prev = None
    while head:
        nxt = head.next      # 先记住后面
        head.next = prev     # 掉头
        prev, head = head, nxt
    return prev

h = Node(1, Node(2, Node(3)))
h = reverse(h)
out = []
while h:
    out.append(h.val)
    h = h.next
print(out)
```

输出 `[3, 2, 1]`。循环里保持的事实：`prev` 是已经反转好的部分，`head` 是还没处理的部分。

### 原地修改：数组题的常见要求

“不用额外数组，删掉所有的 0”。直接在遍历时 `remove` 每次都要搬动后面的元素，而且边遍历边删还会跳过元素。办法是用一个写指针：读指针扫过每个元素，需要保留的就写到写指针处。

```python
def remove_zeros(a):
    w = 0
    for x in a:
        if x != 0:
            a[w] = x
            w += 1
    del a[w:]
    return a

print(remove_zeros([0, 1, 0, 0, 3, 12]))
```

输出 `[1, 3, 12]`，O(n) 时间、O(1) 额外空间。写指针永远不超过读指针，所以不会覆盖还没读的数据。

反复查询某段元素之和时，用[前缀和](prefix-sum.md)预处理。

## 取舍

| 操作 | 动态数组 | 链表 |
|---|---|---|
| 取第 i 个 | O(1) | O(i) |
| 末尾追加 | 均摊 O(1) | 有尾指针时 O(1) |
| 开头插入删除 | O(n) | O(1) |
| 已持有节点，在其后插入 | O(n) | O(1) |
| 按值查找 | O(n) | O(n) |
| 每个元素的额外内存 | 少 | 指针和节点开销 |

“链表插入 O(1)”有前提：你**已经拿着那个位置**。如果要先找到它，查找仍是 O(n)。

实际速度还要看**缓存局部性**：CPU 读内存时会顺带把相邻数据带进缓存，数组顺序遍历因此很占便宜，链表节点散在各处则每一步都可能等内存。多数场景默认用动态数组。

## 工业应用

- Python 标准库的 `deque` 两端增删都是 O(1) 量级，`list` 在头部操作要搬动内存（[文档](https://github.com/python/cpython/blob/main/Doc/library/collections.rst)），见[栈与队列](stack-and-queue.md)。
- 数据库的页把多个元素打包在一起，页之间用指针相连，是两种摆法的折中，见 [B+ 树](b-plus-tree.md)的叶子链表。

## 理解检查

1. 为什么扩容要按比例而不是固定增加 100 个？
   答：固定增量下复制总量仍是 O(n²/100)，只是常数小；按比例才能均摊 O(1)。
2. 插入节点时两行指针赋值写反会怎样？
   答：`A.next = X` 之后再 `X.next = A.next`，X 指向自己，原来的后半段丢失。
3. 怎么在一次遍历中找到链表中点？
   答：快慢两个指针，快的每次两步，慢的一步；快的到头时慢的在中点（见[双指针](two-pointers-sliding-window.md)）。
4. 迁移：文本编辑器要频繁在光标处插入字符，整篇文章存成一个大数组有什么问题？
   答：每次插入都要搬动光标后的全部内容。需要分块或带空隙的缓冲区，让搬动局限在一小段。

## 练习

实现带哨兵节点的双向链表，支持 `push_front`、`remove(node)`、`pop_back`。完成标准：空链表、只有一个节点、删头删尾都通过断言，且代码里没有判断“是不是头节点”的分支。

## 深入：代表题目与工程应用

链表题几乎都由三个动作组合：**哨兵节点**、**快慢指针**、**反转**。删除中间节点和合并两个有序链表：

```python
class Node:
    def __init__(self, val, next=None):
        self.val, self.next = val, next

def build(xs):
    head = None
    for x in reversed(xs):
        head = Node(x, head)
    return head

def values(h):
    out = []
    while h:
        out.append(h.val)
        h = h.next
    return out

def delete_middle(head):                # 删掉下标 n // 2
    dummy = Node(None, head)
    prev, fast = dummy, head
    while fast and fast.next:
        prev, fast = prev.next, fast.next.next
    if prev.next:
        prev.next = prev.next.next
    return dummy.next

def merge(a, b):
    dummy = tail = Node(None)
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b                  # 剩下的整段接上
    return dummy.next

assert values(delete_middle(build([1, 3, 4, 7, 1, 2, 6]))) == [1, 3, 4, 1, 2, 6]
assert values(delete_middle(build([1]))) == [] and values(delete_middle(None)) == []
assert values(merge(build([1, 4]), build([2, 3, 9]))) == [1, 2, 3, 4, 9]
assert values(merge(None, None)) == []
```

找环的入口：快慢指针相遇后，让一个指针回到头，两者都每次走一步，再次相遇处就是入口。原因是头到入口的距离，与相遇点继续走到入口的距离相差整数圈。

代表题：Reverse Linked List、Delete the Middle Node of a Linked List、Odd Even Linked List、Maximum Twin Sum of a Linked List（找中点后反转后半段）、Linked List Cycle II、Merge k Sorted Lists。

工程上：链表节点常嵌在别的结构里，例如 [LRU Cache](lru-cache.md) 的使用顺序、内存分配器的空闲链表。
