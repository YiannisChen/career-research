---
slug: kubernetes
title: Kubernetes
zh: Kubernetes
kind: lesson
short: 声明想要什么状态，由控制循环持续把一群机器上的容器调整到那个状态
importance: useful
difficulty: 2
depth: L2
depth_why: 能看懂一个服务的部署配置，并根据探针、资源和滚动更新解释常见故障
prerequisites: [compute-options, load-balancing]
related: [autoscaling, infrastructure-as-code, containers-isolation]
capabilities: [CAP-12, CAP-09]
refs: []
sources:
  - https://kubernetes.io/docs/concepts/architecture/controller/
  - https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
  - https://kubernetes.io/docs/concepts/services-networking/service/
  - https://kubernetes.io/docs/concepts/workloads/pods/probes/
  - https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/
  - https://kubernetes.io/docs/concepts/configuration/secret/
checked: 2026-12-27
---

## 是什么

Kubernetes（常缩写 K8s）是一个**容器编排系统**：管理一组机器（节点，node），决定[容器](containers-isolation.md)放在哪台、挂了怎么办、怎么升级、别人怎么找到它。你不下达“启动这个容器”的命令，而是写下“我要 3 个副本”，它负责一直维持。

## 为什么需要

你有一个 API 服务，跑 6 个容器，分在 3 台机器上。凌晨一台机器宕机，少了 2 个容器；发新版时要一个个换掉且不中断；容器地址每次重建都变，调用方怎么找到它们？6 个还能手工处理，60 个服务就不行了。

## 最简单的办法

每台机器上写一个脚本：`docker run` 起容器，进程退出就重启；负载均衡器里手工填 IP。

## 它哪里不够

- 脚本只管本机。机器整个没了，没人在别处补起来。
- 进程还在但卡死，脚本以为一切正常。
- 放哪台机器靠人记，容易一台挤爆、一台空着。
- 发版要手工逐台操作，出错了手工回退。

## 怎么工作

### 声明状态 + 控制循环

核心想法像恒温器：你设目标温度（**desired state**），它不断比较当前温度（**current state**），有差距就动作。Kubernetes 里每类对象都有控制器在做这个循环。好处是不依赖某条命令恰好执行成功：漏掉的事件，下一轮比较仍会发现。

```python
desired = 3
running = {"pod-1", "pod-2", "pod-3"}
next_id = 4

def reconcile():
    global next_id
    actions = []
    while len(running) < desired:
        running.add(f"pod-{next_id}")
        actions.append(f"创建 pod-{next_id}")
        next_id += 1
    while len(running) > desired:
        victim = sorted(running)[-1]
        running.remove(victim)
        actions.append(f"删除 {victim}")
    return actions or ["无事可做"]

print(reconcile())
running.discard("pod-2")      # 模拟节点故障
print(reconcile())
print(reconcile())
```

输出：`['无事可做']`、`['创建 pod-4']`、`['无事可做']`。这是教学模型，真实控制器通过 API server 监视对象变化。重复执行也不会多建，这是[幂等](idempotency.md)的又一处应用。

### 四个对象就能读懂大部分部署

| 对象 | 作用 |
|---|---|
| Pod | 最小运行单位，一个或几个紧密配合的容器；随时可能被替换 |
| Deployment | 声明“某镜像要几个副本”，负责滚动更新和回退 |
| Service | 给一组 Pod 一个稳定的名字和地址，把流量分给就绪的那些 |
| ConfigMap / Secret | 配置与敏感值，和镜像分开 |

```mermaid
flowchart TB
  D["Deployment：要 3 个"] --> P1["Pod"]
  D --> P2["Pod"]
  D --> P3["Pod"]
  C["调用方"] --> S["Service 固定地址"]
  S --> P1
  S --> P2
  S --> P3
```

图上两条线是两件事：Deployment 管“数量和版本”，Service 管“流量找谁”。

注意：Secret 默认在底层存储 etcd 里**不加密**，只是和普通配置分开管理。要开启静态加密并限制访问权限。

### 探针：进程活着不等于能服务

- **readiness probe**：没就绪就从 Service 的后端里摘掉，不重启。
- **liveness probe**：连续失败就重启容器。
- **startup probe**：给启动慢的程序留时间，通过前另外两个不起作用。

常见事故：liveness 检查里查了数据库。数据库抖一下，所有 Pod 同时被重启，局部问题变成全站故障。官方文档也提醒错误的 liveness 会造成级联故障。liveness 只回答“这个进程是不是坏到需要重启”。

### request 和 limit

**request** 是调度时预留的量：节点上各 Pod 的 request 加起来不能超过可分配容量。**limit** 是运行时上限：CPU 超了会被限速（throttle），内存超了可能被内核以 OOM（Out Of Memory，内存不足）杀掉。所以“变慢但没报错”先查 CPU 限速，“莫名重启”先查内存。

### 滚动更新

改镜像版本后，Deployment 建一组新 Pod，按设定的速度扩新缩旧；新 Pod 不就绪，旧的就不会被继续拿掉，坏版本会卡住而不是全量上线。前提是 readiness 检查是真的。新旧版本会同时服务一段时间，接口和数据库结构要兼容。

## 取舍

| 得到 | 付出 |
|---|---|
| 自动补副本、滚动更新、统一的部署方式 | 概念多，网络、权限、存储都要懂 |
| 多云和本地都能用同一套配置 | 集群本身要升级和运维（托管版只免掉一部分） |
| 装箱提高机器利用率 | request 设错：太高浪费，太低互相挤压 |

一个服务、几个容器时，托管的容器服务或函数往往更合适（见[计算形态](compute-options.md)）。有状态的数据库放进集群是另一层难度，常直接用托管数据库。

## 工业应用

- **控制器模式**：[官方概念页](https://kubernetes.io/docs/concepts/architecture/controller/)；[Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)；[Service](https://kubernetes.io/docs/concepts/services-networking/service/)。
- **探针**：[liveness、readiness、startup](https://kubernetes.io/docs/concepts/workloads/pods/probes/)。
- **资源**：[requests 与 limits](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)。
- **Secret**：[默认存储方式的说明](https://kubernetes.io/docs/concepts/configuration/secret/)。
- 源码：[kubernetes/kubernetes](https://github.com/kubernetes/kubernetes)。想看一个最小控制器怎么写，可读 [kubernetes/sample-controller](https://github.com/kubernetes/sample-controller)。

## 理解检查

1. 手工删掉 Deployment 管理的一个 Pod，会发生什么？
   答：控制器发现实际数量少于期望，创建一个新的。要减少副本应改 Deployment。
2. Pod 反复重启，日志里没有异常堆栈。可能是什么？
   答：内存超过 limit 被杀，或 liveness 探针超时。看 Pod 的终止原因和事件。
3. 新版本启动要 40 秒，liveness 10 秒后开始检查并很快判失败。会怎样，怎么改？
   答：还没起来就被重启，永远起不来。加 startup probe。
4. 迁移场景：用控制循环的思路设计“让任务队列里每个任务最终有一个执行者”。
   答：定期扫描“应执行但没有存活执行者”的任务并重新分派；执行要可重复，并用[租约](leader-lease-fencing.md)防两个执行者同时写。
