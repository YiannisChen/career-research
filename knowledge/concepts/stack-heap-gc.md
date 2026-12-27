---
slug: stack-heap-gc
title: Stack, Heap and GC
zh: 栈、堆与垃圾回收
kind: lesson
short: 栈上内存随函数返回自动释放；堆上对象活得更久，由程序员或垃圾回收器回收
importance: useful
difficulty: 2
depth: L2
depth_why: 能解释对象放在哪、引用计数和追踪式 GC 的差别，并排查一个内存持续增长的服务
prerequisites: [virtual-memory]
related: [python-data-model, lru-cache, graph-traversal]
capabilities: [CAP-12, CAP-10]
refs: [RES-GEN-10]
sources:
  - https://github.com/python/cpython/blob/3.13/Doc/library/gc.rst
  - https://github.com/golang/website/blob/master/_content/doc/gc-guide.html
  - https://github.com/golang/go/blob/master/src/runtime/HACKING.md
  - https://docs.oracle.com/en/java/javase/21/gctuning/introduction-garbage-collection-tuning.html
checked: 2026-12-27
---

## 是什么

进程的内存里有两块用法不同的区域。**栈**（stack）：每次函数调用压入一帧（局部变量、返回位置），返回时整帧弹掉。**堆**（heap）：随时申请、生命周期与函数调用无关的区域。**GC**（garbage collection，垃圾回收）是自动找出堆上再也用不到的对象并回收。

## 为什么需要

一个 API 服务上线时占 200 MB，三天后 4 GB，被系统杀掉重启，周而复始。要查这种问题，得知道对象什么时候该消失、是谁让它没消失。

## 最简单的办法

全部放栈上：分配只是移动一个指针，释放自动完成。

## 它哪里不够

函数返回，帧就没了。函数里创建的订单对象要返回给调用者、放进缓存、交给别的线程，就不能放在会消失的帧里。另外栈大小有限，递归太深会栈溢出（见[递归与回溯](recursion-backtracking.md)）。

放到堆上就要回答：**谁来释放，什么时候？** 手动释放（C 的 `free`）的三种经典错误：忘了释放（泄漏）、释放后还在用（use-after-free，常成为安全漏洞）、释放两次。

## 怎么工作

### 办法一：引用计数

每个对象记着有几个引用指向它，减到 0 立刻回收。直观、及时。缺点：两个对象互相引用时，外面没人用了，计数仍不为 0。CPython 以引用计数为主，[另有一个回收器专门处理这种引用环](https://github.com/python/cpython/blob/3.13/Doc/library/gc.rst)。

```python
import gc, weakref

class Node:
    pass

gc.disable()                      # 暂停循环回收器，只看引用计数
a = Node()
probe = weakref.ref(a)            # 弱引用不增加计数
del a
print("单个对象 del 后还在?", probe() is not None)

a, b = Node(), Node()
a.other, b.other = b, a           # 引用环
probe = weakref.ref(a)
del a, b
print("引用环 del 后还在?", probe() is not None)
gc.collect()
print("gc.collect() 后还在?", probe() is not None)
gc.enable()
```

CPython 上的输出：

```text
单个对象 del 后还在? False
引用环 del 后还在? True
gc.collect() 后还在? False
```

### 办法二：追踪

从**根**（栈上变量、全局变量、寄存器）出发做[图遍历](graph-traversal.md)，走得到的是活的，走不到的全部回收。环不再是问题。

代价是要扫描，还要应付扫描期间程序在改引用。常见优化：

- **分代**：经验上多数对象很快就死，所以频繁扫年轻对象，偶尔扫老对象。[HotSpot（常用的 Java 虚拟机）的回收器就利用这一点](https://docs.oracle.com/en/java/javase/21/gctuning/introduction-garbage-collection-tuning.html)。
- **并发回收**：和程序同时跑，缩短暂停，代价是额外开销。

### GC 语言里的“泄漏”

GC 只回收**走不到**的对象。走得到但你再也不会用的，它不敢动。典型来源：

- 只进不出的全局字典当缓存（应设上限，见 [LRU Cache](lru-cache.md)）；
- 注册了回调或监听器从不注销；
- 长期存活的闭包抓住了大对象。

## 取舍

| 方式 | 回收时机 | 运行开销 | 主要问题 |
|---|---|---|---|
| 手动 | 自己决定 | 最小 | 容易出错且危险 |
| 引用计数 | 通常立刻 | 每次改引用都要记账 | 处理不了环 |
| 追踪式 GC | 不确定 | 扫描占 CPU，可能暂停 | 需要留出额外堆空间 |

Rust 走另一条路：编译期用所有权规则决定释放点，代价是写代码时要满足这些规则。

文件、连接、锁不要等 GC 来关，用 `with`（见[异常与上下文管理器](python-errors-context.md)）。

## 工业应用

- **Go**：编译器能确定生命周期的值放在 goroutine（Go 的轻量级线程）栈上，否则[逃逸到堆](https://github.com/golang/website/blob/master/_content/doc/gc-guide.html)；`GOGC` 参数在 GC 占用的 CPU 和内存之间调节。goroutine 的[栈从很小开始按需增长](https://github.com/golang/go/blob/master/src/runtime/HACKING.md)（文档举例 2K），这是它能开很多个的原因之一。
- **Python**：见上面 `gc` 文档。容器重启曲线呈锯齿状时，用标准库 `tracemalloc` 对比两个时刻的分配快照。

## 理解检查

1. Python 里函数内的 `x = [1, 2, 3]`，列表在栈上还是堆上？
   答：列表对象在堆上；函数帧里的局部名字只是引用它（见[对象、名字与可变性](python-data-model.md)）。
2. 为什么服务内存涨到一定值后不回落，不一定是泄漏？
   答：分配器可能把释放的内存留着复用，没有还给操作系统。看是否持续无上限增长。
3. 换场景：Java 服务 p99（最慢的 1% 请求）延迟周期性尖峰，CPU 同时升高。怎么验证是不是 GC？
   答：打开 GC 日志，对齐暂停时间和延迟尖峰；再看分配速率和堆大小。

## 练习

写一个每次请求都往全局字典塞 10 KB 的循环，用 `tracemalloc.take_snapshot()` 前后比较。完成标准：快照差异直接指出那一行；改成有上限的缓存后增长停止。
