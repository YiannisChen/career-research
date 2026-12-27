---
slug: crash-recovery
title: Crash Recovery
zh: 崩溃恢复
kind: lesson
short: 重启时先按日志把状态重做到崩溃瞬间，再把没提交的事务撤销掉
importance: useful
difficulty: 3
depth: L2
depth_why: 拿到一段日志能说出哪些重做、哪些撤销，以及恢复中途再崩溃为什么没事
prerequisites: [redo-log, undo-log]
related: [write-ahead-log, failover]
capabilities: [CAP-11, CAP-05]
refs: [RES-GEN-12]
sources:
  - https://dsf.berkeley.edu/cs262/Aries.pdf
  - https://www.postgresql.org/docs/current/wal-configuration.html
  - https://github.com/mysql/mysql-server/blob/trunk/storage/innobase/log/log0recv.cc
  - https://github.com/mysql/mysql-server/blob/trunk/storage/innobase/trx/trx0roll.cc
  - https://github.com/cmu-db/bustub
checked: 2026-12-27
---

## 是什么

数据库异常退出后重新启动时做的事：把数据文件修到一个正确状态。正确的意思是，**已提交的事务全部在，未提交的事务一点不留**。

## 为什么需要

崩溃瞬间有三个事务：T1 已提交，但改过的页还在内存；T2 做到一半，有一页因为内存紧张已经写回磁盘；T3 做到一半，页都没写回。

磁盘现在是混乱的：T1 的改动缺了，T2 的半成品却在。

## 最简单的办法

规定两条：提交前把事务改过的页全部刷盘；未提交事务的页一律不许写回。这样恢复时什么都不用做。

## 它哪里不够

第一条让提交变成多次随机写（见 [WAL](write-ahead-log.md)）。第二条要求一个大事务改过的页全部留在内存里，内存装不下就做不了。

所以主流设计两条都放开：提交时不强制刷页，未提交的页也允许写回。代价是恢复时**既要重做，也要撤销**。

## 怎么工作

经典算法是 **ARIES**（Algorithm for Recovery and Isolation Exploiting Semantics，[Mohan 等人 1992 年的论文](https://dsf.berkeley.edu/cs262/Aries.pdf)），分三步：

```mermaid
flowchart TB
  A["分析：从检查点往日志末尾扫，找出脏页和未结束事务"] --> R["重做：按顺序重放所有改动，包括未提交的"]
  R --> U["撤销：倒序回滚未提交事务，并记录补偿日志"]
```

看一段日志（`A: 500→400` 表示旧值和新值）：

| LSN | 记录 |
|---|---|
| 10 | 检查点 |
| 11 | T1 改 A: 500→400 |
| 12 | T2 改 C: 10→99 |
| 13 | T1 COMMIT |
| 14 | T2 改 D: 7→8 |
| 崩溃 | |

1. **分析**：T1 已提交，T2 没有结束记录。
2. **重做**：11、12、14 全部重做。连没提交的 T2 也重做，目的是先把页精确还原到崩溃瞬间的样子，撤销才有可靠的起点。论文称之为 repeating history（重演历史）。
3. **撤销**：从后往前撤 T2：D 改回 7，C 改回 10。

每撤一步写一条**补偿日志记录**（CLR，Compensation Log Record），说明“这一步已经撤过了”。撤到一半再次断电，下次恢复重做这些补偿记录，接着撤剩下的，不会撤两遍。

重做为什么可以反复做，见 [pageLSN](redo-log.md)。

### 实际系统不完全相同

- **InnoDB**：redo 重放之后，未完成事务由[后台线程回滚](https://github.com/mysql/mysql-server/blob/trunk/storage/innobase/trx/trx0roll.cc)，源码注释说明[回滚进行时已经不算“正在应用 redo”](https://github.com/mysql/mysql-server/blob/trunk/storage/innobase/log/log0recv.cc)。
- **PostgreSQL**：从[检查点记录的 redo 位置开始重做](https://www.postgresql.org/docs/current/wal-configuration.html)。它的 [MVCC](mvcc.md) 把旧行版本留在表里，未提交事务写的版本对别人不可见即可，我推断这就是它不需要 ARIES 那样撤销阶段的原因。

## 取舍

| 得到 | 付出 |
|---|---|
| 提交快，大事务不受内存限制 | 恢复逻辑复杂，是最难测对的代码之一 |
| 检查点越密，恢复越快 | 平时刷盘更多 |
| 可以先开门、后回滚 | 回滚期间相关行可能仍被占用 |

单机恢复再快也要机器能重启。机器坏了要靠[复制](replication.md)和[故障切换](failover.md)。

## 工业应用

除上面两个，[Aurora](aurora-storage.md) 把 redo 应用持续交给存储层做，重启时计算节点不需要先重放一大段日志。

## 理解检查

1. 为什么重做阶段连未提交事务也重做？
   答：撤销记录描述的是“在那个状态上反着改”。先还原到崩溃瞬间的状态，撤销才正确。
2. 撤销做到一半又断电，会不会把同一笔撤两次？
   答：不会。已撤的步骤有补偿记录，恢复时知道从哪里接着撤。
3. 一个跑了两小时的批量更新在提交前崩溃，重启后可能出现什么现象？
   答：要回滚大量改动，耗时长；期间这些行上的访问可能受影响。所以大批量写应分批提交。
4. 多步工作流做到第 3 步进程死了，能照搬“撤销”吗？
   答：只对能撤销的步骤可行。发出的邮件撤不回，要用补偿动作，见 [Outbox 与 Saga](saga-outbox.md)。

## 练习

想做完整版，CMU 15-445 课程的教学数据库 [BusTub](https://github.com/cmu-db/bustub) 是开源的。下面先实现上表那段日志的恢复。

```python
log = [(11, "T1", "A", 500, 400), (12, "T2", "C", 10, 99),
       (13, "T1", "COMMIT", None, None), (14, "T2", "D", 7, 8)]
disk = {"A": 500, "C": 99, "D": 7}          # C 的半成品已写回，A 还没写

done = {t for _, t, k, *_ in log if k == "COMMIT"}
for _, _, key, _, new in log:
    if key != "COMMIT":
        disk[key] = new                     # 重演历史
print("重做后", disk)
for _, txn, key, old, _ in reversed(log):
    if key != "COMMIT" and txn not in done:
        disk[key] = old
print("撤销后", disk)
```

撤销后应为 `A=400, C=10, D=7`。再加上补偿记录：让撤销过程在第一步后“崩溃”，第二次恢复仍得到同样结果，就算完成。这个模型直接写绝对值，所以没用到 pageLSN。
