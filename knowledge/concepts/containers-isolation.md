---
slug: containers-isolation
title: Containers and Isolation
zh: 容器与隔离
kind: lesson
short: 容器是被内核限制了能看见什么、能用多少的普通进程，和宿主机共享一个内核
importance: core
difficulty: 2
depth: L2
depth_why: 能解释 namespace、cgroup、镜像层各管什么，判断某种不可信代码该用容器还是虚拟机隔离
prerequisites: [processes-and-threads, virtual-memory]
related: [compute-options, kubernetes, agent-permissions-sandbox, cpu-scheduling]
capabilities: [CAP-12]
refs: [RES-CO-002-08]
sources:
  - https://github.com/mkerrisk/man-pages/blob/master/man7/namespaces.7
  - https://github.com/torvalds/linux/blob/master/Documentation/admin-guide/cgroup-v2.rst
  - https://github.com/docker/docs/blob/main/content/manuals/engine/containers/resource_constraints.md
  - https://github.com/docker/docs/blob/main/content/manuals/engine/security/_index.md
  - https://github.com/google/gvisor/blob/master/README.md
  - https://github.com/firecracker-microvm/firecracker/blob/main/README.md
checked: 2026-12-27
---

## 是什么

**容器**（container）不是一台小电脑。它是宿主机上的一个或几个[进程](processes-and-threads.md)，内核让它们只看得见自己那一份文件系统、进程号、网络，并限制能用多少 CPU 和内存。

## 为什么需要

一台机器上放两个服务：A 需要某库的 1.x 版本，B 需要 2.x；两个都想监听 8080；A 有内存泄漏，会把 B 一起拖死。你还希望“我电脑上能跑”的东西到服务器上一模一样。

## 最简单的办法

直接在机器上装依赖、起进程。再小心一点：每个项目一个 Python 虚拟环境。

另一个极端：每个服务一台**虚拟机**（virtual machine, VM），各有自己的完整操作系统，由 hypervisor（虚拟机监控器）在硬件上切分。

## 它哪里不够

虚拟环境只隔开 Python 包，系统库、端口、进程、内存仍是共享的。虚拟机隔离得好，但每台都要启动一个内核、预留内存，镜像大、启动慢，放几十个小服务很浪费。

能不能共享一个内核，只把“看得见的”和“用得了的”分开？

## 怎么工作

```mermaid
flowchart TB
  K["宿主机内核（只有一个）"]
  K --> C1["容器 A：自己的文件、PID、网络"]
  K --> C2["容器 B：自己的文件、PID、网络"]
  L["cgroup：CPU、内存上限"] --> C1
  L --> C2
```

### namespace：看得见什么

Linux 的 [namespace 把一种全局资源包装起来，让里面的进程以为自己有独立的一份](https://github.com/mkerrisk/man-pages/blob/master/man7/namespaces.7)。常用几种：mount（文件系统挂载点）、PID（进程号，容器里的第一个进程是 1）、network（网卡、端口）、user（用户身份）。于是两个容器都能监听自己的 8080。

### cgroup：用得了多少

cgroup（control group）给一组进程记账和设限。[`memory.max` 到顶且回收不下来时组内触发 OOM killer](https://github.com/torvalds/linux/blob/master/Documentation/admin-guide/cgroup-v2.rst)（见[虚拟内存](virtual-memory.md)）；`cpu.max` 用完本周期配额就节流（见 [CPU 调度](cpu-scheduling.md)）。

### 镜像：带着文件系统走

**镜像**（image）是分层的只读文件系统加启动配置。运行时在上面加一个可写层。查一个文件从上往下找；改下层文件时先复制到可写层。用 `ChainMap` 模拟这个查找规则（简化模型，真实的是内核的联合文件系统，删除还需要特殊标记）：

```python
from collections import ChainMap

base = {"/bin/python": "3.13", "/etc/conf": "默认"}
app = {"/app/main.py": "v1"}

def run_container():
    return ChainMap({}, app, base)       # 第一个 dict 是可写层

a, b = run_container(), run_container()
a["/etc/conf"] = "A 改过"
print(a["/etc/conf"], b["/etc/conf"], base["/etc/conf"])
print(a.maps[0])
```

输出：

```text
A 改过 默认 默认
{'/etc/conf': 'A 改过'}
```

两个推论：同一基础层在机器上只存一份，省磁盘和下载时间（启动快主要是因为不用另起一个内核）；容器删掉，可写层跟着没了，数据库数据要放在挂载的卷里（见[对象、块与文件存储](cloud-storage.md)）。另外，在后面的层里“删掉”前面层写进的密钥，镜像里仍然有它。

### 启动一个容器时发生了什么

`docker run --memory=256m --cpus=1.5 my-app` 大致是：

1. 找镜像各层，本地没有就从仓库拉取；叠起来并加一个可写层。
2. 创建一组新的 namespace，在里面把这个叠好的目录当作根文件系统。
3. 建一个 cgroup，写入内存上限和 CPU 配额（[`--cpus="1.5"` 等价于每 100 ms 周期给 150 ms 的 CPU 时间](https://github.com/docker/docs/blob/main/content/manuals/engine/containers/resource_constraints.md)）。
4. 配网络：给容器一个虚拟网卡；要从外面访问，就用 `-p` 把宿主机端口转进去。
5. 收紧权限后，执行启动命令。它就是容器里的 1 号进程。

所以“进入容器”不是登录另一台机器，而是在同一组 namespace 里再起一个进程；容器的 1 号进程退出，容器就结束了。1 号进程还要负责处理终止信号和回收僵尸子进程，用 shell 脚本直接当入口时常常忘记转发信号，导致停止容器时要等超时后被强杀。

两个常见误会：`-p` 不写时，容器里监听成功、别的机器却连不上是正常的；程序只监听 `127.0.0.1` 时即使映射了端口也访问不到，因为那是容器自己的回环接口，应监听 `0.0.0.0`。

## 取舍

| | 进程 | 容器 | 虚拟机 |
|---|---|---|---|
| 内核 | 共享 | 共享 | 各自一个 |
| 隔离强度 | 弱 | 中 | 强 |
| 启动与开销 | 最小 | 接近进程 | 较大 |
| 依赖打包 | 无 | 有 | 有 |

共享内核是容器轻的原因，也是它的弱点：内核有漏洞时，[一个漏洞就可能让进程逃出容器](https://github.com/google/gvisor/blob/master/README.md)。运行不可信代码（别人提交的程序、Agent 生成的命令）时，默认配置的容器通常不够。

加固手段：不用 root 跑、去掉多余的 capability（拆分后的 root 权限）、用 seccomp（限制可用系统调用）过滤、只读文件系统、限制网络。[能控制 Docker daemon（后台服务进程）的人基本等于能控制宿主机](https://github.com/docker/docs/blob/main/content/manuals/engine/security/_index.md)，不要把它的 socket 挂进不可信容器。

## 工业应用

- **Docker**：`--memory`、`--cpus` 等参数设置资源上限；[不设限时容器可以耗尽宿主机内存](https://github.com/docker/docs/blob/main/content/manuals/engine/containers/resource_constraints.md)。
- **gVisor**：[在用户态实现一个“应用内核”，挡在应用和宿主内核之间](https://github.com/google/gvisor/blob/master/README.md)，缩小暴露面，代价是部分性能和兼容性。
- **Firecracker**：[用 KVM（Linux 内置的虚拟化功能）运行精简的 microVM](https://github.com/firecracker-microvm/firecracker/blob/main/README.md)，兼顾虚拟机级隔离和较低开销；README 说明它是为 AWS Lambda、Fargate 这类服务开发的。
- **往上一层**：很多容器跨很多机器的编排见 [Kubernetes](kubernetes.md)；云上的选型见[虚拟机、容器与 Serverless](compute-options.md)；给 Agent 做沙箱见[权限、审批与沙箱](agent-permissions-sandbox.md)。

## 理解检查

1. 容器里 `ps` 看到自己的进程是 PID 1，宿主机上呢？
   答：是另一个普通的 PID。PID namespace 只改变容器内看到的编号。
2. 容器里能换一个内核版本吗？
   答：不能，用的是宿主机内核。需要不同内核就要虚拟机。
3. 容器被 OOM 杀掉，但宿主机还有 30 GB 空闲，为什么？
   答：撞到了它 cgroup 的内存上限。
4. 换场景：你做一个让用户提交代码并运行的在线判题服务，只用默认 Docker 容器够吗？
   答：不够。至少限制 CPU、内存、进程数和时间，断网、非 root、只读；面对恶意用户应考虑 gVisor 或 microVM 这类更强隔离。

## 练习

为一个小 Web 服务写 `Dockerfile`，用非 root 用户运行，启动时加内存和 CPU 上限。再写一个故意不停分配内存的接口。完成标准：调用后该容器被杀、宿主机和其他容器不受影响，并能在 `docker inspect` 里找到被 OOM 杀掉的标记。
