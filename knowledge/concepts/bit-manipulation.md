---
slug: bit-manipulation
title: Bit Manipulation
zh: 位运算
kind: lesson
short: 直接操作整数的二进制位，用一个整数表示一组开关或一个子集
importance: background
difficulty: 1
depth: L2
depth_why: 能读懂掩码代码，会置位、清位、测试位，知道异或抵消的用法
prerequisites: [complexity-analysis]
related: [hash-table, authn-authz]
capabilities: [CAP-01]
refs: []
sources:
  - https://redis.io/docs/latest/develop/data-types/strings/bitmaps/
checked: 2026-12-27
---

## 是什么

用与 `&`、或 `|`、异或 `^`、取反 `~`、移位 `<<` `>>` 直接处理二进制位。第 i 位的掩码是 `1 << i`。

## 为什么需要

系统要记录 1 亿用户今天是否登录过。每人只需要“是/否”一位信息。

## 最简单的办法

用 `set` 存登录过的用户 ID。

## 它哪里不够

集合里每个元素要几十字节；如果 ID 是从 0 开始的连续整数，1 亿个开关只需 1 亿比特，约 12.5 MB。

## 怎么工作

| 目的 | 写法 |
|---|---|
| 测试第 i 位 | `x >> i & 1` |
| 置 1 | `x \| (1 << i)` |
| 清 0 | `x & ~(1 << i)` |
| 翻转 | `x ^ (1 << i)` |
| 去掉最低位的 1 | `x & (x - 1)` |
| 取出最低位的 1 | `x & -x` |

异或的性质：`a ^ a = 0`、`a ^ 0 = a`，且与顺序无关。所以“其他数都出现两次，找只出现一次的那个”只要全部异或起来，空间 O(1)。

```python
from functools import reduce
from operator import xor

def single(nums):
    return reduce(xor, nums, 0)

def count_bits(x):                 # x >= 0
    n = 0
    while x:
        x &= x - 1
        n += 1
    return n

def subsets(items):
    return [[v for i, v in enumerate(items) if mask >> i & 1]
            for mask in range(1 << len(items))]

assert single([4, 1, 2, 1, 2]) == 4
assert count_bits(0) == 0 and count_bits(0b1011) == 3
assert len(subsets("abc")) == 8 and subsets("ab") == [[], ["a"], ["b"], ["a", "b"]]
print(bin(12 & -12), -1 >> 3)
```

输出 `0b100 -1`。Python 整数没有固定宽度，负数可以想成左边有无限个 1；需要模拟 32 位时用 `x & 0xFFFFFFFF`。C、Java 里移位超过类型宽度和有符号溢出另有规则，不能照搬。

## 取舍

紧凑、快，但可读性差。给掩码起名字（`CAN_READ = 1 << 0`）。位图只适合 ID 稠密的情况：只有 3 个用户、ID 却到 10 亿时，位图反而浪费。

## 工业应用

- Redis 在字符串上提供位操作（`SETBIT`、`BITCOUNT`、`BITOP`），文档把按整数编号的集合、权限位等列为用途（[文档](https://redis.io/docs/latest/develop/data-types/strings/bitmaps/)）。
- Unix 文件权限 `rwxr-xr-x` 就是 9 个比特，即八进制 `755`（见[认证与授权](authn-authz.md)）。
- Bloom filter 用位数组快速判断“一定不在”，可能误报“在”（见 [LSM Tree](lsm-tree.md)）。

## 理解检查

1. `x & (x - 1) == 0` 能说明什么？
   答：x 至多有一个 1，即 0 或 2 的幂，判断 2 的幂要另外排除 0。
2. 为什么异或能找出单独的数？
   答：成对的值互相抵消为 0，剩下的就是单独值。
3. n = 30 能用掩码枚举全部子集吗？
   答：约 10⁹ 个，纯 Python 里太慢。
4. 迁移：怎样算“昨天和今天都登录”的人数？
   答：两个位图按位与，再数 1 的个数。

## 练习

用一个整数实现 `FlagSet`（add、remove、contains、len）。完成标准：重复 add 不改变大小，remove 不存在的元素不出错，负数下标报错，并与内置 `set` 在随机操作下一致。

## 深入：代表题目与工程应用

Single Number、Number of 1 Bits、Counting Bits（`dp[i] = dp[i >> 1] + (i & 1)`）、Reverse Bits、Missing Number、Sum of Two Integers、Minimum Flips to Make a OR b Equal to c。
