---
slug: python-idioms
title: Python Idioms
zh: 常用写法：读得懂，也写得出
kind: guide
short: 解包、真值判断、短路、推导式、排序 key 和字典默认值这些每天都会见到的写法
importance: core
difficulty: 1
depth: L4
depth_why: 不查资料能写出这些写法，并说出每个在什么输入下会出错
prerequisites: [python-cheatsheet]
related: [python-composition, python-data-model]
capabilities: [CAP-01, CAP-02]
refs: []
sources:
  - https://docs.python.org/3/library/functions.html
  - https://docs.python.org/3/library/stdtypes.html#truth-value-testing
checked: 2026-12-28
---

这些写法课上未必讲，题解和项目代码里到处都是。每一节先看场景，照着敲一遍，再看常见错误。

## 解包：一次取出几个值

场景：坐标、区间、(节点, 深度)、字典的键值对。

```python
r, c = (2, 3)
a, b = 1, 2
a, b = b, a                              # 交换，不需要临时变量
first, *rest = [1, 2, 3]
assert (first, rest) == (1, [2, 3])

for i, (start, end) in enumerate([(1, 3), (5, 8)]):   # 嵌套解包
    assert start < end
for name, score in {"ana": 90}.items():
    assert (name, score) == ("ana", 90)

def args(*a, **kw):
    return a, kw
assert args(*[1, 2], **{"k": 3}) == ((1, 2), {"k": 3})
```

常见错误：个数对不上是 `ValueError`；`for k, v in d` 只遍历键（要 `d.items()`）。

## 真值判断与短路

场景：“队列空了吗”“有队头且它过期了吗”“没传名字就用默认值”。

假值只有这些：`None`、`False`、`0`、`""`、空容器，以及自定义了 `__bool__`/`__len__` 且返回假的对象。`and`、`or` 从左到右，**一旦结果确定就停**，并且返回的是某个操作数本身。

```python
q = []
assert not (q and q[0] > 0)              # q 空时不会执行 q[0]
assert ("" or "anonymous") == "anonymous"
assert (0 or 10) == 10                   # 0 是合法值时，这就是 bug

def limit_of(limit=None):
    return 10 if limit is None else limit
assert limit_of(0) == 0 and limit_of() == 10
```

常见错误：用 `x or default` 处理可能为 0、空串、空列表的值；用 `if node.val:` 代替 `if node is not None:`。

## 推导式与生成器表达式

场景：过滤、转换、建索引、建二维表。

```python
users = [{"id": 1, "active": True}, {"id": 2, "active": False}]
ids = [u["id"] for u in users if u["active"]]
by_id = {u["id"]: u for u in users}                 # dict
seen = {u["id"] % 2 for u in users}                 # set
grid = [[0] * 3 for _ in range(2)]                  # 每行是独立列表
flat = [x for row in grid for x in row]             # 顺序和嵌套 for 一样
total = sum(x * x for x in range(4))                # 不建中间列表
assert ids == [1] and by_id[2]["active"] is False and len(flat) == 6 and total == 14
assert any(u["active"] for u in users) and not all(u["active"] for u in users)
assert all([]) is True and any([]) is False
```

常见错误：`[[0] * 3] * 2` 两行是同一个列表；生成器只能遍历一次；超过两层循环加条件时改回普通 `for`。

## enumerate、zip、相邻元素

```python
nums = [4, 1, 7]
assert [(i, x) for i, x in enumerate(nums, start=1)] == [(1, 4), (2, 1), (3, 7)]
assert list(zip("ab", [1, 2, 3])) == [("a", 1), ("b", 2)]     # 以短的为准
assert [b - a for a, b in zip(nums, nums[1:])] == [-3, 6]     # 相邻差
assert list(zip(*[(1, "x"), (2, "y")])) == [(1, 2), ("x", "y")]  # 转置
assert list(reversed(nums)) == nums[::-1] == [7, 1, 4]
```

常见错误：`range(len(nums))` 再取下标；长度应当相等时忘了 `zip(..., strict=True)`（3.10 起）。

## 排序、取最值

```python
tasks = [("b", 2), ("a", 1), ("c", 2)]
assert sorted(tasks, key=lambda t: (-t[1], t[0])) == [("b", 2), ("c", 2), ("a", 1)]
assert max(tasks, key=lambda t: t[1]) == ("b", 2)        # 并列取第一个
assert min([], default=0) == 0
assert sorted({"b": 1, "a": 2}) == ["a", "b"]            # 对 dict 排序得到键
```

`sorted` 返回新列表，`list.sort()` 原地改并返回 `None`。排序是稳定的：键相同的元素保持原顺序。

常见错误：`nums = nums.sort()`；字符串降序想用 `-key`（字符串没有负号，改用 `reverse=True` 或分两次稳定排序）。

## 字典的默认值

```python
from collections import Counter, defaultdict
count = {}
for ch in "aab":
    count[ch] = count.get(ch, 0) + 1
assert count == Counter("aab")

groups = defaultdict(list)
for word in ["eat", "tea", "tan"]:
    groups["".join(sorted(word))].append(word)
assert groups["aet"] == ["eat", "tea"]

d = {}
d.setdefault("k", []).append(1)          # 没有就放入默认值，再返回它
assert d == {"k": [1]} and d.pop("missing", None) is None
```

常见错误：读 `defaultdict` 里不存在的键会**插入**它，判断存在要用 `in`；遍历字典时增删键会 `RuntimeError`，先 `for k in list(d):`。

## 哨兵值与切片

```python
best = float("inf")
for x in [5, 2, 8]:
    best = min(best, x)
assert best == 2

s = [0, 1, 2, 3, 4]
assert (s[:2], s[-2:], s[::2], s[10:]) == ([0, 1], [3, 4], [0, 2, 4], [])  # 切片越界不报错
assert " ".join(["a", "b"]) == "a b" and "a,b".split(",") == ["a", "b"]

if (n := len(s)) > 3:                    # 海象运算符：赋值并使用
    assert n == 5
```

常见错误：在循环里 `s += piece` 拼长字符串（用列表收集再 `"".join`）；切片是复制，O(k)，递归里反复切片会把 O(n) 变成 O(n²)。

## 字符与 itertools

场景：字母计数数组、前缀和、枚举组合。

```python
from itertools import accumulate, combinations, product

slot = [0] * 26
for ch in "abca":
    slot[ord(ch) - ord("a")] += 1
assert slot[:3] == [2, 1, 1] and chr(ord("a") + 2) == "c"

assert list(accumulate([3, 1, 4], initial=0)) == [0, 3, 4, 8]     # 前缀和
assert list(combinations("abc", 2)) == [("a", "b"), ("a", "c"), ("b", "c")]
assert len(list(product([0, 1], repeat=3))) == 8
assert -7 // 2 == -4 and -7 % 2 == 1 and divmod(7, 2) == (3, 1)    # 向下取整
assert int(-7 / 2) == -3                                          # 向零取整
```

常见错误：以为 `//` 向零取整，负数时差 1；组合的结果是指数级的，只在规模很小时枚举。

## 理解检查

1. `x = data.get("retries") or 3`，当 `data = {"retries": 0}` 时 `x` 是多少？
   答：3。0 是假值。应写 `data.get("retries", 3)`，或显式判断 `is None`。
2. `if stack and stack[-1] == "(":` 为什么两个条件不能换顺序？
   答：短路保证栈空时不访问 `stack[-1]`；换过来空栈会 `IndexError`。
3. （换场景）按分数从高到低、同分按名字从小到大排，怎么写？
   答：`sorted(rows, key=lambda r: (-r.score, r.name))`。
4. `zip(names, scores)` 少了一个分数会发生什么？
   答：静默丢掉最后一个名字；要报错用 `strict=True`。

## 练习

不看本页写 `group_by(items, key)`，返回 `dict`，组内保持原顺序；再写一行取出元素最多的组。完成标准：空输入返回 `{}`；并列时取先出现的组。下一步：[组合数据结构](python-composition.md)。
