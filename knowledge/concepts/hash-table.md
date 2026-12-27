---
slug: hash-table
title: Hash Table
zh: 哈希表
kind: lesson
short: 用哈希函数把键直接换算成数组位置，平均一步找到，代价是没有顺序
importance: core
difficulty: 2
depth: L3
depth_why: 能解释冲突和扩容，知道平均 O(1) 的前提，能手写一个简单版本
prerequisites: [array-and-linked-list]
related: [two-pointers-sliding-window, lru-cache, consistent-hashing, hash-index]
capabilities: [CAP-01]
refs: []
sources:
  - https://github.com/python/cpython/blob/main/Objects/dictobject.c
  - https://github.com/openjdk/jdk/blob/master/src/java.base/share/classes/java/util/HashMap.java
checked: 2026-12-27
---

## 是什么

保存“键 → 值”对应关系的结构。它对键算一个整数（**哈希值**），再用这个整数决定放在数组的哪个格子。Python 的 `dict` 和 `set` 都是它。

## 为什么需要

网站有 100 万用户，每次请求要按邮箱找到用户记录。邮箱是字符串，没法像 `users[5]` 那样当下标用。

## 最简单的办法

把记录放进列表，逐个比较邮箱。平均比较 50 万次。

## 它哪里不够

改成按邮箱排序再[二分查找](binary-search.md)，约 20 次，但新增用户时[数组](array-and-linked-list.md)要搬动数据。数组按下标访问是 O(1)，如果能**从键直接算出下标**，连 20 次都不需要。

## 怎么工作

### 哈希函数

`下标 = hash(key) % 格子数`。好的哈希函数要快、同一个键每次结果相同、不同的键尽量分散。

### 冲突

键的可能取值远多于格子数，两个键落到同一格子不可避免。两种主流处理：

- **链地址法（chaining）**：每个格子挂一个小列表，同格的都放进去。
- **开放寻址（open addressing）**：格子里只放一个；被占了就按固定规则探查下一个格子。删除时要留“墓碑”标记，否则后面的键会查不到。

### 扩容

格子里的平均元素数叫**负载因子（load factor）**。它越高，冲突越多。超过阈值就开一个更大的数组，把所有键重新放一遍。和动态数组一样，偶尔一次 O(n)，均摊 O(1)。

```python
class HashMap:
    def __init__(self):
        self.buckets, self.size = [[] for _ in range(8)], 0

    def _bucket(self, key):
        h = 0
        for ch in key:                      # 固定的字符串哈希，结果可复现
            h = (h * 31 + ord(ch)) & 0xFFFFFFFF
        return self.buckets[h % len(self.buckets)]

    def put(self, key, value):
        b = self._bucket(key)
        for pair in b:
            if pair[0] == key:
                pair[1] = value
                return
        b.append([key, value])
        self.size += 1
        if self.size > 0.75 * len(self.buckets):
            self._grow()

    def get(self, key, default=None):
        for k, v in self._bucket(key):
            if k == key:
                return v
        return default

    def _grow(self):
        old = [p for b in self.buckets for p in b]
        self.buckets = [[] for _ in range(len(self.buckets) * 2)]
        for k, v in old:
            self._bucket(k).append([k, v])

m = HashMap()
for i in range(1000):
    m.put(f"user{i}@x.com", i)
print(m.get("user42@x.com"), m.get("nobody"), m.size, len(m.buckets))
```

输出 `42 None 1000 2048`。注意查找时哈希相同还要**比较键本身**。

### 为什么“平均” O(1)

前提是键被打散、负载因子有上限。如果所有键落进一个格子，查找退化成 O(n)。攻击者可以故意构造冲突的键拖垮服务，所以一些语言给字符串哈希加了随机种子：Python 进程之间 `hash("a")` 的结果默认不同，不要把它存盘或跨机器使用。

### 键必须不可变

放进表之后键的哈希值若改变，就再也找不到了。这是 Python 不允许 `list` 当 `dict` 键的原因，`tuple` 可以。

### 用哈希表解题的三种套路

- **记见过的**：去重、判断是否出现过，用 `set`。
- **记次数**：字母异位词、出现最多的元素，用计数字典。
- **记“分组的特征”**：把同类映射到同一个键。例如把单词按排序后的字母分组，`eat`、`tea`、`ate` 的键都是 `aet`。

```python
from collections import defaultdict

groups = defaultdict(list)
for word in ["eat", "tea", "tan", "ate", "nat", "bat"]:
    groups["".join(sorted(word))].append(word)
print(list(groups.values()))
```

输出 `[['eat', 'tea', 'ate'], ['tan', 'nat'], ['bat']]`。难点通常在选什么当键：它要让“应该算同一类”的东西完全相等，让不同类的不相等。

## 取舍

| | 哈希表 | 有序结构（[平衡树](balanced-bst.md)） |
|---|---|---|
| 按键查、插、删 | 平均 O(1) | O(log n) |
| 最小值、下一个、范围查询 | 要扫全部 | O(log n) 起步 |
| 最坏情况 | O(n) | 有保证 |
| 内存 | 留空格子换速度 | 每节点存指针 |

“需要顺序吗”是选型时的第一个问题。

## 工业应用

- **CPython `dict`**：用开放寻址，保持约三分之二以下的填充，并按插入顺序遍历，见 [`dictobject.c`](https://github.com/python/cpython/blob/main/Objects/dictobject.c)。想读真实实现，从这个文件开头的长注释开始。
- **Java `HashMap`**：链地址法；单个格子过长时（源码中阈值为 8，且表容量至少 64）把链表转成[红黑树](red-black-tree.md)，避免最坏情况退化太狠，见[源码](https://github.com/openjdk/jdk/blob/master/src/java.base/share/classes/java/util/HashMap.java)。
- 数据库里的[哈希索引](hash-index.md)和 Hash Join（见 [Join 算法](join-algorithms.md)）是同一思路。
- 多台机器分键时，`% 机器数` 会在扩容时几乎全部搬家，需要[一致性哈希](consistent-hashing.md)。

## 理解检查

1. 两个不同的键哈希到同一格子，查找怎么区分？
   答：格子里同时存键，逐个比较键是否相等。
2. 开放寻址里删除一个元素后直接清空格子，会出什么问题？
   答：探查链被截断，原本排在它后面的键查不到。要放墓碑标记。
3. 要频繁查“分数在 80 到 90 之间的学生”，该用哈希表吗？
   答：不该。哈希打乱了顺序，只能全扫。用排序数组或有序树。
4. 迁移：两数之和，数组长 n，要找和为 target 的一对下标，怎么做到 O(n)？
   答：遍历时先在字典里查 `target - x`，再把 `x → 下标` 放进去。

## 练习

给上面的 `HashMap` 加 `delete`，再改成开放寻址版本。完成标准：插入、删除、再插入的随机操作序列下，结果始终和内置 `dict` 一致。

## 深入：代表题目与工程应用

| 题目 | 键是什么 |
|---|---|
| Two Sum | 已经见过的值 → 下标 |
| Unique Number of Occurrences、Find the Difference of Two Arrays | 值、次数 |
| Determine if Two Strings Are Close | 字符集合与次数的多重集合 |
| Equal Row and Column Pairs | 把整行转成 `tuple` |
| Longest Consecutive Sequence | 集合里只从序列起点往后数 |
| Insert Delete GetRandom O(1) | 哈希表记下标，配合数组 |

工程上：请求去重与[幂等](idempotency.md)键、内存缓存、按键分区，本质都是“用什么当键”。
