---
type: lab
id: LAB-PRD-175-01
product_id: PRD-175
title: 写冲突、重试、热点和 write skew
level: L3
hours: 3
cost: free
account_required: false
experience: concept
runs: 本机 PostgreSQL 和模拟裁决器，不是 DSQL
platforms: [linux]
verified_platforms: [linux]
verified_on: 2026-12-24
steps: [adjudicator, setup, conflict, skew, retry, hotkey]
---

# Lab：写冲突、重试、热点和 write skew

**目标**：练 DSQL 要求应用自己承担的四件事：提交冲突、幂等重试、热点 key、write skew。

**这不是 DSQL。** 差别要先记住：

| | 本地 PostgreSQL 16（`REPEATABLE READ`） | Aurora DSQL |
|---|---|---|
| 写同一行 | 第二个事务**加行锁等待**，前者提交后报 `40001` | 不等待，各自缓冲，**`COMMIT` 时裁决**，后提交者得 `40001` |
| 死锁 | 可能 | 没有 |
| `FOR UPDATE` | 阻塞 | 不阻塞，只参与裁决 |
| `SERIALIZABLE` | 有 | 没有 |
| `pg_sleep` 等 | 可用 | 不要假设可用（未核实） |
| 分布、时钟、多 Region | 无 | 有 |

`adjudicator.py` 用几十行模拟“提交时裁决”，补上锁行为的差别。它是教学玩具，不是 DSQL 的实现。

**前提**：Python 3、PostgreSQL 16 的二进制。不需要账号或任何付费资源。实测环境：Ubuntu 24.04、4 核云容器、PostgreSQL 16.16（默认配置，`fsync=on`）、Python 3.13、psycopg2-binary 2.9.13。

## 1. 裁决器（不需要数据库，30 分钟）

在 `products/amazon-aurora-dsql/lab/` 下，先读 `adjudicator.py`，猜六个事务谁会中止：

```bash
python3 adjudicator.py
```

实测输出：

```text
same row (write-write):
  B (commits first) committed
  A aborted: balance changed after snapshot 0
  balance: 80
write skew, snapshot isolation:
  alice committed
  bob committed
  still on call: 0
write skew, SI + FOR UPDATE:
  alice committed
  bob aborted: bob changed after snapshot 0
  still on call: 1
write skew, read-set check (serializable-like):
  alice committed
  bob aborted: alice changed after snapshot 0
  still on call: 1
```

（`FOR UPDATE` 一例里报哪个 key 取决于集合遍历顺序，可能是 alice 或 bob。）

**产出**：说明“只查写集合”为什么放过 write skew；查读集合多付什么代价。

## 2. 启动本地 PostgreSQL（10 分钟）

用**普通用户**执行（`initdb` 拒绝 root；root 环境可切到 `postgres` 用户，我就是这样跑的）：

```bash
export PG=/usr/lib/postgresql/16/bin
mkdir -p /tmp/dsql-lab
$PG/initdb -D /tmp/dsql-lab/data -U postgres --auth=trust -E UTF8 --no-locale
$PG/pg_ctl -D /tmp/dsql-lab/data -l /tmp/dsql-lab/pg.log \
  -o "-p 5461 -k /tmp/dsql-lab -c listen_addresses=''" -w start
python3 -m venv /tmp/dsql-venv && . /tmp/dsql-venv/bin/activate
pip install -r requirements.txt
```

`trust` 认证只适合这种不监听网络的临时实例。脚本会删掉并重建自己的表，不要把 `LAB_DSN` 指向有数据的库。

## 3. 冲突什么时候被发现（20 分钟）

```bash
python conflict.py
```

```text
read 100
read 100
T1 committed
T2 SQLSTATE 40001 after waiting 1.00s: could not serialize access due to concurrent update
final balance 90
```

**产出**：T2 等的 1 秒是什么。同样的时序在 DSQL 上，T2 的 `UPDATE` 和 `COMMIT` 各会怎样？（对照步骤 1。）

## 4. Write skew（40 分钟）

规则：至少一人值班。Alice 和 Bob 同时退出。

```bash
python skew.py
```

```text
repeatable read        results: left, left       still on call: 0
rr + FOR UPDATE        results: 40001, left      still on call: 1
rr + guard row         results: 40001, left      still on call: 1
serializable (not DSQL) results: 40001, left      still on call: 1
```

哪一方得到 `40001` 随机，汇总一致；连续跑 5 次结果相同。

- **FOR UPDATE**：DSQL [支持](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html)，但只保护“读到的行”，防不住并发插入出来的新行（推断）。
- **守卫行**：让两个事务写同一行，两边都成立，代价是这一行成为热点。
- **Serializable**：DSQL 没有。

**练习**：改成“每个 shift 最多 3 人”，用 `INSERT` 加人。哪种修法还有效？

## 5. 重试与幂等（40 分钟）

```bash
python retry.py
```

```text
naive       balance 40  ledger rows 2
idempotent  balance 70  ledger rows 1
concurrent duplicate rejected with SQLSTATE 23505
after replay: balance 70
```

提交成功但响应丢失时，朴素重试扣了两次。幂等版把 `request_id` 主键和扣款放在**同一个事务**。

两个区别要分清：`40001` 表示这次没提交，重放整个事务是安全的；连接超时表示**结果未知**，只有幂等键能让重试安全。并发重复请求在本地得到 `23505`（唯一约束）；在 DSQL 上可能表现为 `40001`，未核实，所以代码两种都接。

**产出**：说明为什么把幂等检查放在事务外会出错；加上“同一 key 不同金额”的测试。

## 6. 热点 key（40 分钟）

```bash
python hotkey.py
```

16 个线程各记 50 个事件，事务内 `pg_sleep(0.002)` 模拟业务处理。一次实测（你的数字会不同）：

| 配置 | 提交 | `40001` 次数 | 浪费的尝试 | 吞吐 |
|---|---|---|---|---|
| 单行，无退避 | 800/800 | 10,634 | 93% | 334 tx/s |
| 单行，指数退避加 jitter | 800/800 | 1,167 | 59% | 362 tx/s |
| 16 个分片行 | 800/800 | 548 | 41% | 1,956 tx/s |
| 只追加（随机主键） | 800/800 | 0 | 0% | 4,396 tx/s |

退避减少了浪费，但单行吞吐几乎不变：瓶颈是串行化本身。要提升只能改数据模型。分片计数读时要求和，只追加要另做汇总。DSQL 对中止事务[照样计 DPU](https://docs.aws.amazon.com/aurora-dsql/latest/userguide/billing-metering.html)，浪费直接变成费用；具体金额本 Lab 无法测。

**产出**：你的主项目里哪一行会是热点？怎么改？

## 清理

```bash
$PG/pg_ctl -D /tmp/dsql-lab/data -m fast -w stop
deactivate; rm -rf /tmp/dsql-lab /tmp/dsql-venv
```

## 完成后应能回答

1. 悲观锁和提交时裁决，冲突代价分别落在哪里？
2. 哪些错误可以直接重放，哪些需要幂等键？
3. 为什么加机器解决不了单行热点？
4. 这个 Lab 的哪些结论不能套用到 DSQL？

## 可选扩展（未执行，需要自己判断）

在 [Playground](https://playground.dsql.demo.aws/) 试建表和 `EXPLAIN`；它能否开两个并发会话复现 `OC000`，Unknown。用真实集群跑这些脚本需要 AWS 账号和 IAM token 认证，要改连接方式和建表语句（例如一个事务一条 DDL）并去掉 `pg_sleep`，可能产生费用，见[产品页第 6 节](README.md)。
