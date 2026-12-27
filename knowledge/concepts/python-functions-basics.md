---
slug: python-functions-basics
title: Functions Basics
zh: 函数、参数和返回值
kind: lesson
short: 把一段逻辑起个名字，说清输入和输出；分清 return 与 print、改对象与换名字
importance: core
difficulty: 1
depth: L3
depth_why: 能把一段脚本拆成有参数和返回值的函数并写 assert 测试，不再靠 print 和全局变量传结果
prerequisites: [python-cheatsheet]
related: [python-oop-basics, python-functions-closures, python-data-model]
capabilities: [CAP-01, CAP-02]
refs: []
sources:
  - https://docs.python.org/3/tutorial/controlflow.html
checked: 2026-12-27
---

## 是什么

**函数**是一段起了名字的代码：从**参数**拿输入，用 `return` 交出**返回值**。定义时不执行，调用时才执行。

```python
def area(width, height):      # width、height 是形参
    return width * height

result = area(3, 4)           # 3、4 是实参
assert result == 12
```

## 为什么需要

要算三门课的平均分，每门丢掉最低分。不用函数，就要把“排序、切掉第一个、求和、除”抄三遍。后来规则改成“丢两个最低分”，三处都要改，漏一处不会报错，只是结果不对。

## 最简单的办法

写成一个没有参数的函数，读全局变量，结果 `print` 出来：

```python
scores = [60, 90, 80]

def show_average():
    s = sorted(scores)[1:]
    print(sum(s) / len(s))

show_average()      # 输出 85.0
```

## 它哪里不够

- 只能算全局的那一个 `scores`。
- 结果只出现在屏幕上，别的代码拿不到，也没法 `assert`。

先猜下面打印什么：

```python
def double(x):
    print(x * 2)

y = double(5)
print(y)
```

输出是两行：

```text
10
None
```

`print` 是给人看的，`return` 是给调用者的。没有执行到 `return` 的函数返回 `None`。

## 怎么工作

### 第一步：输入走参数，输出走返回值

```python
def average(scores, drop=1):
    kept = sorted(scores)[drop:]
    return sum(kept) / len(kept)

assert average([60, 90, 80]) == 85.0
assert average([60, 90, 80], drop=0) == 230 / 3
```

`drop=1` 是**默认值**。调用时可以按位置传，也可以写名字（`drop=0`），写名字更不容易传错顺序。

### 第二步：想清边界

`average([])` 会怎样？`kept` 是空的，除以 0。要决定空输入是返回 `None` 还是报错，然后写进代码：

```python
def average(scores, drop=1):
    if drop < 0:
        raise ValueError("drop must be >= 0")
    kept = sorted(scores)[drop:]
    if not kept:
        return None
    return sum(kept) / len(kept)

assert average([]) is None
assert average([70]) is None           # 丢掉唯一一个，什么都不剩
assert average([70], drop=0) == 70
try:
    average([1, 2], drop=-1)
except ValueError:
    print("rejected")
```

为什么要挡负数？`sorted(x)[-1:]` 是“只留最后一个”，不报错但意思全错。这类问题只有主动想输入范围才能发现。`raise` 的用法见[异常与资源管理](python-errors-context.md)。

`return` 会立刻结束函数，所以先处理特殊情况、后写主逻辑，缩进会浅很多。

### 第三步：返回多个值

```python
def min_max(a):
    return min(a), max(a)      # 实际返回一个元组

low, high = min_max([3, 1, 2])
assert (low, high) == (1, 3)
```

### 第四步：改对象，还是换名字

传参时，形参和实参指向**同一个对象**。先猜三个输出：

```python
def add_item(items):
    items.append(9)        # 修改那个对象

def replace_items(items):
    items = [9]            # 只让局部名字指向新列表

def increase(n):
    n += 1                 # 整数不可变，只换了局部名字

a, b, c = [1], [1], 1
add_item(a)
replace_items(b)
increase(c)
print(a, b, c)
```

输出 `[1, 9] [1] 1`。如果函数不打算修改调用者的数据，就先复制（`items = list(items)`）再改，或用 `sorted` 这类返回新对象的操作。

### 第五步：局部变量

函数里赋值过的名字，默认是这个函数的局部变量。下面会报错：

```python
count = 0

def hit():
    count += 1             # 读一个还没赋值的局部变量

try:
    hit()
except UnboundLocalError:
    print("UnboundLocalError")
```

可以写 `global count`，但更好的做法是把当前值作为参数传入、把新值返回。如果有一组状态要跨多次调用保存，就该用[类](python-oop-basics.md)。

### 第六步：默认值不要用可变对象

默认值只在**定义函数时**创建一次：

```python
def bad(x, seen=[]):
    seen.append(x)
    return seen

assert bad(1) == [1]
assert bad(2) == [1, 2]      # 上次的还在

def good(x, seen=None):
    if seen is None:
        seen = []
    seen.append(x)
    return seen

assert good(1) == [1]
assert good(2) == [2]
```

### 测试失败时怎么自己查

下面的函数应当返回最长的单词：

```python
def longest(words):
    best = ""
    for w in words:
        if len(w) > len(best):
            best = w
        return best

got = longest(["a", "abc"])
assert got == "a"          # 这是错误行为：本应是 "abc"
```

做法：1）找最小的失败输入，这里两个单词就够；2）说出期望和实际：期望 `abc`，实际 `a`；3）在循环里打印 `w` 和 `best`，发现只打印了一次；4）原因是 `return` 缩进在循环里；5）改完，把这个输入留作测试。更系统的方法见[调试方法](python-debugging.md)。

## 取舍

| 选择 | 好处 | 代价 |
|---|---|---|
| 纯函数（只看参数，只返回结果） | 好测试，好复用 | 状态要由调用者保存 |
| 原地修改参数 | 省一次复制 | 调用者可能没料到 |
| 返回 `None` 表示没有 | 简单 | 调用者容易忘记检查 |
| 抛异常 | 错误不会被悄悄忽略 | 调用者要决定在哪处理 |

一个函数只做一件事。名字里出现 and 时，通常可以拆成两个。把函数当值传递、装饰器等见[函数、闭包与装饰器](python-functions-closures.md)。

## 工业应用

函数签名就是接口：后端的请求处理函数、[工具调用](tool-calling.md)里提供给模型的工具，都要说清参数、返回值和失败时的行为。对外部传来的参数先校验再使用，和本页挡住负数 `drop` 是同一件事。

## 理解检查

1. `print(sorted([2,1]))` 和 `return sorted([2,1])` 有什么区别？
   答：前者只显示在屏幕上，函数返回 `None`；后者把列表交给调用者。
2. 函数里写 `nums = nums + [1]`，调用者的列表变吗？写 `nums += [1]` 呢？
   答：前者不变（造了新列表并换名字）；后者会变（列表的 `+=` 是原地扩展）。
3. `def log(msg, tags={})` 有什么风险？
   答：所有调用共用一个字典，往里写的内容会带到下一次调用。
4. （换场景）写一个 `charge(balance, amount)`，钱不够时怎么表达？
   答：抛异常或返回明确的结果（如 `(False, balance)`），不要只打印提示，也不要返回一个看起来正常的余额。

## 练习

写 `second_largest(nums)`：返回第二大的**不同**值，没有则返回 `None`。先写测试：`[]`、`[1]`、`[2, 2]`、`[3, 1, 2]` 应得 `2`、`[5, 5, 4]` 应得 `4`、全负数。完成标准：全部通过，且调用后传入的列表没有被改动。下一步：[类、self 与实例状态](python-oop-basics.md)。
