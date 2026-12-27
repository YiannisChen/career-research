---
slug: cloud-storage
title: Object, Block and File Storage
zh: 对象、块与文件存储
kind: lesson
short: 按整个对象、按磁盘块、按共享文件目录访问的三种云存储
importance: core
difficulty: 2
depth: L2
depth_why: 给定一种数据能选对存储类型，并说出它的访问方式、故障范围和费用来源
prerequisites: [cloud-service-models]
related: [file-system, fsync-durability, cloud-cost, aurora-storage]
capabilities: [CAP-12, CAP-10]
refs: []
sources:
  - https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html
  - https://docs.aws.amazon.com/AmazonS3/latest/userguide/DataDurability.html
  - https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html
  - https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html
  - https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html
  - https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volumes.html
  - https://docs.aws.amazon.com/efs/latest/ug/whatisefs.html
checked: 2026-12-27
---

## 是什么

云上存数据主要有三种形态，区别是**你用什么接口访问**：

- **块存储（block storage）**：给虚拟机一块虚拟磁盘，按固定大小的块读写，上面自己建[文件系统](file-system.md)。
- **文件存储（file storage）**：一个多台机器能同时挂载的共享目录。
- **对象存储（object storage）**：通过 HTTP 接口按 key（名字）存取整个对象，对象放在 bucket（桶）里。

## 为什么需要

一个视频分享应用有三类数据：用户上传的视频（单个几百 MB，写一次读很多次，总量不断涨）；数据库文件（不停小块随机改写）；一组处理机器要共同读写的字幕工作目录。把它们放进同一种存储，必然有两类很别扭。

## 最简单的办法

**全部写到虚拟机的本地磁盘。** 代码就是普通的 `open()` 和 `write()`。

## 它哪里不够

- 机器没了，数据可能跟着没了。
- 第二台应用机看不到第一台存的视频。
- 磁盘容量要提前划，满了服务就写失败。
- 下载流量全走应用服务器，占掉它的带宽和连接。

## 怎么工作

### 块存储：可分离的磁盘

虚拟磁盘独立于虚拟机存在：实例停了、换了，卷还在，可以挂到新实例上。代价是范围有限：AWS 的 EBS（Elastic Block Store）卷与实例必须在**同一个 AZ**，默认也只在一个 AZ 内保存数据（见 [Region 与 AZ](regions-availability-zones.md)）。要防 AZ 级故障，靠快照或上层复制。数据库需要频繁的原地小写和 [fsync](fsync-durability.md)，通常放这里。

### 文件存储：多机共享目录

AWS 的 EFS（Elastic File System）支持 NFS（Network File System，网络文件系统协议），多台机器挂载后像本地目录一样用；Regional 类型跨多个 AZ 冗余保存。适合依赖文件路径的现有程序。代价是每次元数据操作都走网络，大量小文件时会慢，单价通常高于对象存储。

### 对象存储：按 key 存整个对象

```text
PUT  /bucket/videos/u42/abc.mp4     上传整个对象
GET  /bucket/videos/u42/abc.mp4     取整个对象（也可取一段字节范围）
```

它看着像目录，实际上 `videos/u42/abc.mp4` 整串是一个 key。由此推出特点：

- **通常不能原地改中间几个字节**，改就是写一个新对象。
- 容量几乎不用规划，由服务扩展。
- 冗余由服务做：S3 Standard 在至少三个 AZ 上保存多份（One Zone 类型只在一个 AZ）。
- S3 现在对 PUT 和 DELETE 提供强一致的 read-after-write：写成功后立刻读就能读到新版本。

**让客户端直连。** 应用不必中转大文件：后端验证用户身份后，生成一个**预签名 URL（presigned URL）**，它带有过期时间和签名，浏览器拿它直接上传或下载。要记住：拿到 URL 的人在过期前都能用，所以有效期要短。

**并发写同一个 key。** 默认后写的覆盖先写的。S3 支持条件写：带 `If-None-Match` 表示“只有 key 不存在才写”，带 `If-Match` 表示“版本没变才写”。这就是[乐观并发控制](optimistic-concurrency-control.md)的同一个想法。下面是本地模拟，不是 S3 的实现：

```python
store = {}  # key -> (version, body)

def put(key, body, if_match=None, if_none_match=False):
    cur = store.get(key)
    if if_none_match and cur:
        return "412 已存在"
    if if_match is not None and (not cur or cur[0] != if_match):
        return "412 版本已变"
    store[key] = (cur[0] + 1 if cur else 1, body)
    return f"200 version={store[key][0]}"

print(put("report", "初稿", if_none_match=True))
print(put("report", "另一个人的初稿", if_none_match=True))
v = store["report"][0]
print(put("report", "A 的修改", if_match=v))
print(put("report", "B 的修改", if_match=v))
```

输出依次是 `200 version=1`、`412 已存在`、`200 version=2`、`412 版本已变`。B 需要重新读，再合并自己的修改。

## 取舍

| | 块 | 文件 | 对象 |
|---|---|---|---|
| 访问方式 | 磁盘设备 | 挂载目录 | HTTP API |
| 多机同时访问 | 一般一台（有特例） | 可以 | 可以 |
| 原地小修改 | 适合 | 可以 | 不适合 |
| 单次操作延迟 | 低 | 中 | 较高 |
| 典型内容 | 数据库、系统盘 | 共享工作目录 | 图片、视频、备份、日志、数据湖 |

延迟一行是一般趋势，不是保证值。

费用不只有“每 GB 每月”：对象存储还按请求次数、取回和流出流量收费。对象存储有多种**存储类别**：不常访问的类别存储单价低，但可能有取回费用、最短保存期或取回等待。访问模式不确定时，S3 Intelligent-Tiering 会按访问情况自动换层（有对象监控费）。见[云成本](cloud-cost.md)。

**持久性不是可用性，也不是备份。** 持久性（durability）指数据不丢；可用性（availability）指现在能不能访问。多 AZ 冗余防硬件故障，防不了你自己的代码删错文件——那要靠版本控制（versioning）和备份。

## 工业应用

- **Amazon S3**：[对象、key 与强一致性](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html)、[冗余](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DataDurability.html)、[条件写](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html)、[预签名 URL](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html)、[存储类别](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html)。
- **Amazon EBS**：[卷与 AZ 的关系](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volumes.html)。
- **Amazon EFS**：[NFS 与 Regional / One Zone 类型](https://docs.aws.amazon.com/efs/latest/ug/whatisefs.html)。
- 数据库也在重新设计存储层，例如 [Aurora 把日志发给分布式存储](aurora-storage.md)。[LSM Tree](lsm-tree.md) 的文件写完不改，这一点与对象存储的特点很合；我推断这是不少分析和数据系统把不可变文件放进对象存储的原因之一。

## 理解检查

1. 为什么不把数据库的数据文件直接当对象存进对象存储、每次修改重写？
   答：数据库频繁改很小的部分。对象按整个写，改几十字节要重写整个对象，延迟和请求费用都不可接受。要这么做需要专门设计的存储层。
2. 用户上传 2 GB 视频，为什么让浏览器直传比经过应用服务器好？
   答：不占应用的带宽、内存和连接时间；应用只做鉴权和签发 URL。
3. 虚拟机上的块存储卷，实例所在 AZ 故障了，能马上挂到另一个 AZ 吗？
   答：不能直接挂。卷属于原 AZ，要从快照在别的 AZ 建新卷，快照之后的写入会丢。
4. 迁移场景：agent 任务要保存几 MB 的中间产物，可能重试多次。怎样避免重试覆盖掉已完成的结果？
   答：key 里带任务 ID 和步骤号，写时用“不存在才写”的条件；第二次写失败就读已有结果继续，这是[幂等性](idempotency.md)。

## 练习

为虚构的照片应用写一页存储设计：列出原图、缩略图、用户资料、应用日志四类数据，各选一种存储，写清 key 的命名方式、谁能读写、保存多久。**做完的标准**：能回答“某张照片被误删能否找回”“一个 AZ 挂掉哪类数据暂时读不到”，每个回答都指向设计里的一行。
