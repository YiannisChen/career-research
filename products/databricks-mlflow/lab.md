---
type: lab
id: LAB-PRD-003-01
product_id: PRD-003
title: 追踪并评测一个权限申请 Agent
level: L3
hours: 3
cost: free
account_required: false
verified_version: "3.19.0"
experience: product
runs: MLflow 3.19.0 开源版
platforms: [linux]
verified_platforms: [linux]
verified_on: 2026-12-24
steps: [setup, trace, evaluate, gate, storage, outage, overload, otlp]
---

# Lab：追踪并评测一个权限申请 Agent

**目标**：亲手走一遍“看到问题 → 写成检查 → 修复 → 拦住回归”，再看清 trace 存在哪里、什么时候会丢。

**前提**：Python 3.11 以上（在 3.12 上验证），会用命令行。不需要账号、API key 或任何付费资源。脚本里用一个写死规则的 planner 代替 LLM，因此结果可复现，指标变化只来自代码。

**预期时间**：约 3 小时，含阅读代码和回答问题。运行本身只要几分钟。

**工程概念**：span 树、幂等与超时后核对、代码化授权、回归门槛、异步导出与背压、采样、OTLP。

## 0. 准备

在 `products/databricks-mlflow/lab/` 下：

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export MLFLOW_DISABLE_TELEMETRY=true MLFLOW_DISABLE_AGENT_HINT=true
mlflow server --backend-store-uri sqlite:///mlflow.db --port 5000
```

保持 server 运行。另开一个终端，进同一目录并执行上面的 `source` 和 `export` 两行。浏览器打开 `http://127.0.0.1:5000`。

## 1. 追踪

```bash
python agent.py v1
python agent.py v2
```

v1 输出 `{'status': 'granted', 'writes': 2}`，v2 是 `'writes': 1`。在 UI 的 `permission-agent-lab` 实验里打开 **Traces**，对比两条 trace。

**产出**：指出 v1 的哪个 span 报错、之后发生了什么、v2 多了哪两个 span。

## 2. 评测与发布门槛

先读 `evaluate.py` 里的 8 个案例和两个 scorer，猜 v1 的分数，再运行：

```bash
python evaluate.py v1 --gate   # 退出码 1
python evaluate.py v2 --gate   # 退出码 0
```

| 版本 | correct_status | no_duplicate_write | 门槛 |
|---|---|---|---|
| v1 | 0.750 | 0.625 | GATE FAILED |
| v2 | 1.000 | 1.000 | GATE PASSED |

在 **Evaluation runs** 里比较两次运行。

### 门槛为什么不能只看 mean

MLflow 3.19.0 只对拿到分数的行求均值。scorer 抛异常、返回 `None` 或 `NaN`，或者应用本身报错，那一行就从分母里消失。实测：4 个案例只有 1 个有分数，`mean` 仍是 1.000。

所以 [gate.py](lab/gate.py) 在证据缺失时一律拦截：案例数不对、缺 trace、任何一行没有有限的分数、有 scorer 或应用报错，最后才用全部案例算均值。`no_duplicate_write` 也一样：返回 `granted` 却找不到写入 span，算失败，不算“没有重复”。

```bash
python -m unittest test_gate     # 8 个测试，用临时 SQLite，不需要 server
```

**练习**：加一个案例（例如自己给自己审批高风险角色），让 v2 失败；先写期望结果，再改代码让它通过。

## 3. 看存储

```bash
python inspect_db.py
```

你会看到 `trace_info`、`spans`、`assessments` 等表，以及最新一条 trace 的每个 span。

**产出**：回答 scorer 的打分存在哪张表，span 的输入输出存在哪一列。

## 4. server 挂了会怎样

先写下预测，再做两个实验。

```bash
python outage.py      # 提示时停掉 server，再按回车
```

然后保持 server 停止，运行：

```bash
python agent.py v2
MLFLOW_HTTP_REQUEST_MAX_RETRIES=1 MLFLOW_HTTP_REQUEST_TIMEOUT=5 python agent.py v2
```

实测结果：

| 场景 | 结果 |
|---|---|
| 运行中 server 挂掉 | 业务调用 0.20 秒正常返回；flush 等了约 248 秒后放弃，只有一条 warning，这条 trace 没有送达 |
| 启动时 server 不在，默认配置 | 脚本约 4 分钟后在 `set_experiment` 处抛异常，Agent 根本没运行 |
| 启动时 server 不在，短重试 | 约 2 秒后失败 |

做完后重启 server。

**产出**：说明观测系统的初始化和退出为什么不能无限期卡住业务，你会怎样改 `setup()` 让 Agent 在没有 server 时照常运行。

## 5. 过载与采样

```bash
python overload.py default
MLFLOW_ASYNC_TRACE_LOGGING_MAX_QUEUE_SIZE=10 MLFLOW_ASYNC_TRACE_LOGGING_MAX_WORKERS=1 python overload.py tiny
MLFLOW_TRACE_SAMPLING_RATIO=0.1 python overload.py sampled
MLFLOW_ENABLE_ASYNC_TRACE_LOGGING=false python overload.py blocking
```

一次实测结果（4 核云容器，本地 SQLite；你的数字会不同）：

| 配置 | 存下 / 产生 | 应用循环 | 含导出 |
|---|---|---|---|
| default | 500 / 500 | 0.26 s | 11.6 s |
| tiny | 10 / 500 | 0.33 s | 1.7 s |
| sampled | 55 / 500 | 0.21 s | 2.6 s |
| blocking | 500 / 500 | 22.6 s | 22.6 s |

重跑时换 label（如 `default2`），否则计数会累加。

**产出**：三句话说明你的服务会选哪种配置、丢了怎么发现、哪些记录绝不能放在这条通道里。

## 6. 不用 MLflow SDK 接入

```bash
python otel_client.py
python inspect_db.py
```

`otel_client.py` 只用 OpenTelemetry SDK，经 OTLP 发到 server。最新 trace 应是 `otel_refund`，类型 `UNKNOWN`。

**产出**：说明和 `@mlflow.trace` 相比少了什么信息。

## 完成后应能回答

1. 为什么“最终回答正确”不代表这次执行正确？
2. v1 的重复写入是怎么发生的？v2 的 `has_role` 检查在什么情况下仍然不够（提示：并发的两个 worker）？
3. 确定性 scorer 和 LLM judge 各适合检查什么？
4. 队列满时为什么选择丢弃？什么业务不能接受？
5. 开源版换成 Databricks 托管版，这个 Lab 的哪些部分不用改？
6. 8 个案例的 1.000 能证明什么，不能证明什么？
7. 哪些“没有数据”的情况会让一个天真的门槛放行？

## 清理

停掉 server，删除 `.venv`、`mlflow.db` 和 `mlartifacts/`（如有）。

## 可选扩展（未实测，可能产生费用）

把 `plan()` 换成真实模型调用，或加一个 LLM judge。需要自备模型 API 或本地模型；先确认价格。不要用真实个人数据。
