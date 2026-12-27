---
slug: python-oop-basics
title: Classes from Zero
zh: 类、self、__init__ 与实例状态
kind: lesson
short: 类是造对象的模板；__init__ 给每个实例建立自己的状态，self 指当前这个实例
importance: core
difficulty: 1
depth: L3
depth_why: 能从空文件写出带 __init__ 和两三个方法的类，说清哪些东西要放在 self 上
prerequisites: [python-functions-basics]
related: [class-design-warmup, python-classes, python-data-model]
capabilities: [CAP-02]
refs: []
sources:
  - https://docs.python.org/3/tutorial/classes.html
checked: 2026-12-27
---

## 是什么

**类**（class）是模板，**实例**（instance）是照模板造出来的一个具体对象。实例身上保存的数据叫**属性**，写在类里的函数叫**方法**。面向对象编程（Object-Oriented Programming，OOP）在入门阶段就是这件事：把数据和操作它的函数放在一起。

## 为什么需要

要记两个银行账户：Ana 有 100，Bo 有 50，可以存、可以取，余额不能为负。每个账户的数据不同，操作规则相同。

## 最简单的办法

用字典装数据，函数接收字典：

```python
def make_account(owner):
    return {"owner": owner, "balance": 0}

def deposit(account, amount):
    account["balance"] += amount

ana = make_account("Ana")
deposit(ana, 100)
assert ana["balance"] == 100
```

这已经能用。[函数](python-functions-basics.md)加数据，就是类要做的事的手工版。

## 它哪里不够

- 键名写错（`account["balence"] = 1`）不报错，悄悄多出一个键。
- 哪些函数可以用在账户上，看代码才知道。
- 任何地方都能写 `ana["balance"] = -999`，规则没有固定的家。

## 怎么工作

### 第一步：空的类

```python
class Account:
    pass

a = Account()
a.balance = 100        # 直接给这个实例加属性
assert a.balance == 100
```

`Account()` 造出一个实例。但每次手动加属性很容易漏。

### 第二步：`__init__`

```python
class Account:
    def __init__(self, owner):
        self.owner = owner
        self.balance = 0

ana = Account("Ana")
bo = Account("Bo")
ana.balance = 100
assert (ana.balance, bo.balance) == (100, 0)
```

`__init__` 在实例刚造出来时自动运行，负责建立初始状态。调用 `Account("Ana")` 时，Python 先造一个空实例，把它作为 `self` 传进 `__init__`，`"Ana"` 传给 `owner`。`__init__` 不需要 `return`。

### 第三步：`self` 是什么

```python
class Account:
    def __init__(self, owner):
        self.owner = owner
        self.balance = 0

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("amount must be positive")
        self.balance += amount

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("amount must be positive")
        if amount > self.balance:
            return False
        self.balance -= amount
        return True

ana = Account("Ana")
ana.deposit(100)
Account.deposit(ana, 20)          # 和上一行是同一种调用
assert ana.balance == 120
assert ana.withdraw(500) is False and ana.balance == 120
assert ana.withdraw(120) is True and ana.balance == 0
print("ok")
```

`ana.deposit(100)` 就是 `Account.deposit(ana, 100)`。点号前面的对象自动成为第一个参数，习惯上叫 `self`。所以定义方法时要写 `self`，调用时不用传。

`amount <= 0` 和“余额不够”处理方式不同：负金额是调用者写错了，抛异常；余额不够是正常业务结果，返回 `False`。

### 第四步：`self.x` 和 `x`

`self.x` 存在实例上，方法结束后还在。不带 `self.` 的 `x` 是局部变量，方法结束就没了。先猜输出：

```python
class Tally:
    def __init__(self):
        self.total = 0

    def add(self, n):
        total = self.total
        total += n            # 只改了局部变量

t = Tally()
t.add(5)
print(t.total)
```

输出 `0`。这是初学时最常见的错误之一，修法是 `self.total += n`。

判断标准：**下一次调用还需要这个值吗？** 需要就放 `self` 上，否则用局部变量。

### 第五步：类属性的坑

写在类体里、不在方法里的变量由所有实例共用：

```python
class Bag:
    items = []                 # 错：共用

    def add(self, x):
        self.items.append(x)

a, b = Bag(), Bag()
a.add(1)
assert b.items == [1]
```

每个实例自己的状态一律在 `__init__` 里建立。更深入的解释和 `dataclass` 见[类与 dataclass](python-classes.md)。

### 第六步：不变量

**不变量**是任何时候都应当成立的事实，这里是 `balance >= 0`。`__init__` 建立它，每个方法结束时仍要保持它。外部代码通过方法操作，而不是直接改属性。想提示“内部属性，别直接碰”，命名为 `_balance`，这只是约定，Python 不会阻止。

### 报错怎么看

| 现象 | 原因 |
|---|---|
| `TypeError: ... takes 1 positional argument but 2 were given` | 方法定义漏写了 `self` |
| `AttributeError: ... has no attribute 'balance'` | `__init__` 没赋值，或拼错 |
| `NameError: name 'balance' is not defined` | 方法里漏写 `self.` |
| 打印出 `<bound method ...>` | 调用方法漏了括号 |

## 取舍

| 写法 | 适合 |
|---|---|
| 函数 | 输入到输出，不需要记住什么 |
| 类 | 状态要跨多次调用保存，且有规则要守 |
| `dataclass` | 只是一组字段 |

不要为了“面向对象”给每个函数套一个类。继承在小题目里很少需要。

## 工业应用

服务里的数据库客户端、缓存、连接池通常都是这种形状：构造时接收配置，方法在内部状态上操作。面试里的 Class Design 题也是：给出几个方法名和行为，让你决定 `__init__` 里放什么。

## 理解检查

1. `ana.deposit(100)` 传了几个参数？
   答：两个：`self`（即 `ana`）和 `amount`。
2. 两个实例的 `balance` 为什么互不影响？
   答：各自在 `__init__` 里执行了 `self.balance = 0`，属性存在各自身上。
3. 方法里写 `count += 1` 而 `count` 只在 `self` 上，会怎样？
   答：`UnboundLocalError`。应写 `self.count += 1`。
4. （换场景）设计停车场：容量 10，车进出。`__init__` 放什么，不变量是什么？
   答：`capacity` 和正在场内的车牌集合；不变量是集合大小不超过容量。用集合还能拒绝同一辆车重复进场。

## 练习

从空文件写 `Stack`：`push`、`pop`、`peek`、`size`。完成标准：空栈 `pop` 和 `peek` 返回 `None`；两个实例互不影响；`push(None)` 之后 `size` 为 1（想想这时返回值有什么歧义）。下一步：[Counter 与 RecentCounter](class-design-warmup.md)。
