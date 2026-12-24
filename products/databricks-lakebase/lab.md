---
type: lab
id: LAB-PRD-001-01
product_id: PRD-001
title: 在本地跑 Neon：分支、PITR、多数派和故障
level: L3
hours: 3
cost: free
account_required: false
verified_version: "neon@fa504217, PostgreSQL 17.5"
experience: concept
runs: 开源 Neon，不是 Lakebase 托管服务
platforms: [linux]
verified_platforms: [linux]
verified_on: 2026-12-24
steps: [build, start, branch, pitr, quorum, pageserver, baseline, cleanup]
---

# Lab：在本地跑 Neon

**目标**：亲眼看到分支不拷数据、从历史 LSN 找回误删数据、少数派时提交挂起、超时后“写没写进去”有两种答案。

**前提**：Linux，约 4 核、15 GB 内存、10 GB 空闲磁盘；Rust（`rustup`）；非 root 用户（Postgres 不能用 root 跑）。不需要账号或任何付费资源。

**预期时间**：构建约 25 分钟（4 核），实验和回答问题约 3 小时。

**工程概念**：WAL 与 LSN、多数派提交、copy-on-write、PITR、无状态 compute、超时语义。

## 和 Lakebase 的区别（先读）

| 本地 | Lakebase 托管版 |
|---|---|
| 开源 Neon，一台机器，pageserver 关了 fsync，对象存储是本地目录 | 多机多可用区加云对象存储 |
| compute 是一个本地进程，`shared_buffers=1MB`，本地文件缓存大小为 0 | 虚拟机、大缓存、预热池 |
| 挂起和唤醒要手动执行 | 控制面和 proxy 自动完成 |
| `full_page_writes=on` | 公司称已去掉 |
| 没有 Unity Catalog、synced tables、LTAP、自动扩缩 | 有 |

所以下面的毫秒数**只能说明数量级关系**，不能当作 Lakebase 的性能。

实测环境：Ubuntu 24.04.5 云容器，4 vCPU，15 GB，Rust 1.88.0，neon `fa504217`。容器没有 IPv6，`compute_ctl` 绑定 `[::]` 失败，打了 [一个三行补丁](lab/neon-ipv4.patch)；有 IPv6 的机器 `build.sh` 不会打。

## 0. 构建

```bash
sudo apt install build-essential libtool libreadline-dev zlib1g-dev flex bison libseccomp-dev \
  libssl-dev clang pkg-config libpq-dev cmake protobuf-compiler libprotobuf-dev \
  libcurl4-openssl-dev libicu-dev
cd products/databricks-lakebase/lab
./build.sh            # 默认装到 /tmp/lakebase-lab，可用 LAB=... 改
```

`build.sh` 从空目录整跑过一次：退出码 0，4 vCPU 上用时约 20 分钟（Rust 工具链和系统依赖事先装好）。用这次构建重跑了第 1–7 步，现象与下面记录一致，毫秒数有小幅波动。只编 `postgres-v17` 会在 `postgres_ffi` 处报 `'c.h' file not found`，需要另装 v14–v16 的头文件，脚本里已包含。

使用的端口：compute 5462，safekeeper 5454–5456 和 7676–7678，pageserver 64000、9898，另有 1234、1235、9993、50051、55433、55434。

## 1. 启动

```bash
./run.sh 01_start.sh
```

[neon.toml](lab/neon.toml) 把默认的 1 个 safekeeper 改成 3 个。实测输出：

```text
17.5
g#1:127.0.0.1:5454,127.0.0.1:5455,127.0.0.1:5456
on
1MB
basebackup_ms: 26, basebackup_bytes: 81606, start_postgres_ms: 25, config_ms: 0, total_startup_ms: 54
restart 1: stop 后到第一条查询返回 124 ms
restart 2: stop 后到第一条查询返回 131 ms
restart 3: stop 后到第一条查询返回 127 ms
```

可能看到一行 `pg_ctl: directory ... storage_controller_db does not exist`，不影响运行。

**产出**：compute 启动时只取了约 80 KB，数据在哪里？

## 2. 分支

先猜：库大 10 倍，建分支慢多少？

```bash
./run.sh 02_branch.sh
```

```text
scale 10 逻辑大小 157 MB
创建分支 22 ms；pageserver 磁盘 143 MB -> 144 MB
scale 100 逻辑大小 1503 MB
创建分支 18 ms；pageserver 磁盘 1469 MB -> 1469 MB
启动分支 compute 并完成首个查询 120 ms
dev 分支账户数 10000000
dev 分支删除后 9000000
main 仍是 10000000
```

跑了两次，建分支都在 18–22 ms。**产出**：打开 `pageserver/src/tenant.rs` 的 `branch_timeline_impl`，说出新分支的元数据里记了什么。

## 3. 误删与时间点恢复

```bash
./run.sh 03_pitr.sh
```

```text
删除前 LSN = 0/57C1AFB8
事故后 main 行数 0
rescue 分支行数 1000
main 行数不变 0
```

**产出**：真实事故里你通常不知道“删除前的 LSN”，该怎么找？恢复后应用要改什么？

## 4. 对照：整库拷贝

```bash
PGBIN=/usr/lib/postgresql/16/bin ./run.sh 06_copy_baseline.sh
```

用系统里的 PostgreSQL 16（unix socket）和 `pg_basebackup`。`PGBIN` 不在默认路径时按上面的写法传入，`run.sh` 会把它带进脚本：

```text
scale 10（累计集群 340 MB）: pg_basebackup 拷贝 366 ms，副本 196 MB
scale 100（累计集群 2707 MB）: pg_basebackup 拷贝 1961 ms，副本 1699 MB
```

版本不同（16 对 17），拷贝的是整个集群，且都在页缓存里，所以只看趋势：拷贝随数据量增长，分支不随。

## 5. 停掉 safekeeper

先写下预测：停两个后，插入会报错、成功还是挂住？超时的那行最后在不在？

```bash
./run.sh 04_quorum.sh
```

```text
insert 1: 退出码 0，33 ms
--- 停掉 sk1
insert 2: 退出码 0，33 ms
--- 再停 sk2
insert 3: 退出码 124，10004 ms
客户端超时后可见行: 1,2
19229 active SyncRep | insert into q(id) values (3)
--- 恢复 sk1
恢复后可见行: 1,2,3
```

客户端在 10 秒时被杀掉（退出码 124 来自 `timeout`），但服务端进程还在等多数派；`sk1` 回来后这行出现了。

## 6. 停掉 pageserver

```bash
./run.sh 05_pageserver_down.sh
```

```text
健康时扫描大表: 退出码 0，26873 ms
--- 停掉 pageserver
写小表: 退出码 124，10005 ms
扫描大表: 退出码 124，10004 ms
连查 pg_stat_activity 也 10 s 没有返回
--- 恢复 pageserver
w 表内容: 退出码 0，3257 ms 0
扫描大表: 退出码 0，24105 ms
```

（输出中省略了扫描结果值 0。另一次运行健康扫描为 19.6 秒。）

和第 5 步对比：客户端看到的同样是超时，但这次 `insert` 的值 1 **没有**写进去。推断：它卡在读取所需页面上，还没走到提交。同样的错误，两种结局。

健康时扫 1000 万行要 20 多秒，是因为本地没有像样的缓存，几乎每页都经网络向 pageserver 要。它说明缓存对这个架构有多重要。

**产出**：为你自己的服务写出“写请求超时后”的处理步骤。

## 7. 清理

```bash
./run.sh 07_stop.sh        # 实测输出：已全部停止
rm -rf /tmp/lakebase-lab   # 构建目录约 7 GB
```

## 完成后应能回答

1. 为什么第 5 步停一个 safekeeper 没影响，停两个就挂住？5 个节点时能坏几个？
2. 第 5 步和第 6 步同样超时，为什么结果不同？客户端能区分吗？
3. 分支建得快，读分支里的旧数据要付什么代价？历史保留 30 天要付什么代价？
4. 如果 Agent 每次尝试都开一个分支，谁负责删？不删会阻碍什么（提示：父分支历史的回收）？
5. 哪些结论能推广到 Lakebase，哪些不能？

## 没有做的

自动挂起与 proxy 唤醒、自动扩缩、分支链深度对读延迟的影响、Lakebase 托管版的任何操作（需要账号，可选，费用见[产品页](README.md#6-版本试用与费用)）。
