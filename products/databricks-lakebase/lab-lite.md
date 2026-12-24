---
type: lab
id: LAB-PRD-001-02
product_id: PRD-001
title: 轻量路线：用普通 PostgreSQL 理解 Lakebase 解决什么问题
level: L3
hours: 1
cost: free
account_required: false
experience: concept
runs: 本机的普通 PostgreSQL，不是 Neon 也不是 Lakebase
platforms: [macos, linux]
verified_platforms: [linux]
verified_version: "PostgreSQL 16.16"
verified_on: 2026-12-24
steps: [start, wal, copy, pitr, quorum, cleanup]
---

# Lab：轻量路线（macOS 可用）

**这是本地概念实验，不是 Lakebase 产品体验。** 它只需要一个普通 PostgreSQL，约 1 小时，不用 Rust，不用编译 Neon，不用账号。想看真正的存储计算分离，再做 [Neon 版](lab.md)。

**目标**：看懂 Lakebase 要改掉的默认行为：复制测试库要拷全部数据，恢复要搬一份底座再回放 WAL，多数派提交下超时不等于没写入。

**前提**：macOS 或 Linux，非 root 用户，1 GB 空闲磁盘。macOS：

```bash
brew install postgresql@17
```

脚本会自己找 Homebrew 或 `/usr/lib/postgresql` 下的二进制；装在别处时用 `PGBIN=/path/to/bin ./lite.sh start`。不需要启动系统自带的数据库服务，脚本在 `/tmp/pglite-lab` 建临时实例，只用 unix socket（端口号 5470–5473）。

**实测范围**：只在 Ubuntu 24.04 加 PostgreSQL 16.16 上跑过全部步骤。**macOS 上没有跑过**，脚本按 bash 3.2 和 BSD 工具写；如果失败，看 `/tmp/pglite-lab/*.log`。

在 `products/databricks-lakebase/lab/lite/` 下运行。

## 1. 启动

```bash
./lite.sh start
```

## 2. WAL 和 LSN

先猜：插入 1 万行，WAL 写得比表文件多还是少？

```bash
./lite.sh wal
```

```text
插入前 LSN 0/1529218，插入后 0/1752AF8
写了 2214 kB WAL；表文件 1384 kB
```

**产出**：LSN 是什么？为什么“某个时刻的数据库”可以用一个 LSN 表示？

## 3. “复制一份测试库”的代价

```bash
./lite.sh copy
```

```text
200000 行：整库拷贝 137 ms，副本 68 MB
2000000 行：整库拷贝 494 ms，副本 310 MB
```

拷贝时间和磁盘随数据量增长。Neon 和 Lakebase 的分支只记录一个起点 LSN，所以不随数据量增长（对照 [Neon 版第 2 步](lab.md)）。

## 4. 时间点恢复

```bash
./lite.sh pitr
```

```text
删除前 LSN = 0/1C01FC40
恢复实例启动并完成回放 129 ms
主库行数 0，恢复实例行数 1000
```

你做了三件事：保留底座拷贝、归档 WAL、回放到目标 LSN。**产出**：数据库是 1 TB、底座是一周前的，哪一步会慢？

## 5. 多数派提交和超时

主库加两个备库，要求主库和任意一个备库落盘才算提交。先写下预测：两个备库都停掉后插入会怎样，那一行最后在不在？

```bash
./lite.sh quorum
```

```text
insert 1: 成功，108 ms
--- 停掉 s1
insert 2: 成功，110 ms
--- 再停 s2
insert 3: 5 秒未返回，客户端放弃
客户端放弃后可见行: 1,2
还在等的后端: SyncRep | insert into k values (3)
--- 恢复 s1
恢复后可见行: 1,2,3
```

耗时里大部分是启动 `psql` 和轮询间隔，不代表提交延迟。

**和 Neon / Lakebase 的区别**：这里主库自己的磁盘是一份必需的副本，主库丢了要做 failover。Neon 的 compute 不负责持久性，由 safekeeper 的多数派决定，compute 可以随时丢掉。共同点是客户端超时后，这条写入之后仍可能出现。

## 6. 清理

```bash
./lite.sh stop
```

## 完成后应能回答

1. 为什么整库拷贝做测试环境，数据越大越不可行？
2. 恢复需要哪两样东西？恢复点目标（RPO）由哪一样决定？
3. 写请求超时后，客户端应该怎样确认结果，为什么不能直接重试？
4. 这个实验里缺了什么，使它不能说明 scale to zero 和秒级分支？
