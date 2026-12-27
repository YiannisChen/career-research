---
slug: ci-cd
title: CI/CD
zh: CI/CD 与发布
kind: lesson
short: 每次改动自动构建和测试，再按可观察、可回退的步骤发布到生产
importance: core
difficulty: 2
depth: L3
depth_why: 能为一个服务写出流水线，选择发布方式，并判断某个改动能不能安全回滚
prerequisites: [git-code-review, testing-strategy]
related: [observability, incident-debugging, infrastructure-as-code, kubernetes]
capabilities: [CAP-04, CAP-09]
refs: [RES-GEN-19]
sources:
  - https://docs.github.com/en/actions/get-started/continuous-integration
  - https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-configurations.html
checked: 2026-12-27
---

## 是什么

**CI**（Continuous Integration，持续集成）：大家频繁把改动合到一起，每次都自动构建和测试。**CD** 有两种叫法：Continuous Delivery（持续交付，随时可以发布，按按钮发）和 Continuous Deployment（持续部署，通过检查就自动上线）。把这些步骤串起来的自动流程叫 **pipeline**（流水线）。

## 为什么需要

一个团队两周发一次版。发版日把三十个改动打成一个包，手工登录服务器、拉代码、装依赖、重启。上线后下单报错，没人知道是三十个里哪一个引起的；回退要靠记忆把步骤倒着做一遍。

问题有两个：**一次改太多**，以及**发布过程依赖人的记忆**。

## 最简单的办法

在自己电脑上跑测试，通过后 SSH（远程登录）到服务器执行几条命令。

## 它哪里不够

- “我电脑上能过”：本地装过的依赖、环境变量，服务器上没有。
- 忘了跑测试不会有人知道。
- 重启瞬间请求失败；坏版本一次性给了所有用户。
- 没记录发布的是哪个版本。

## 怎么工作

```mermaid
flowchart TB
  P["开 PR"] --> C["CI: 干净环境装依赖、检查、测试"]
  C --> M["评审通过后合并"]
  M --> B["构建一次, 得到带版本号的产物"]
  B --> S["部署到测试环境"]
  S --> K["小流量 canary"]
  K -->|指标正常| F["全量"]
  K -->|指标变差| R["回滚到上一产物"]
```

### 干净环境和同一份产物

CI 在一台临时机器上从零开始，所以依赖必须写在文件里并锁定版本。构建只做一次，得到一个不可变的**产物**（例如容器镜像），测试环境和生产环境部署同一个它，环境差异只由配置决定。

GitHub Actions 里，流水线写在仓库的 YAML 文件里，可以[由推送代码等事件触发，在 GitHub 托管或自己管理的机器上运行](https://docs.github.com/en/actions/get-started/continuous-integration)，结果显示在 PR 上。一个最小例子：

```yaml
name: check
on: [pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: {python-version: "3.12"}
      - run: pip install -r requirements.txt
      - run: pytest
```

流水线要快。跑四十分钟，大家就会攒大改动，回到原点。先跑快的检查，让失败尽早出现。

### 三种发布方式

| 方式 | 做法 | 特点 |
|---|---|---|
| Rolling（滚动） | 一批批替换实例 | 省资源；期间新旧版本共存 |
| Blue/green（蓝绿） | 起一套完整新环境，切流量 | 切回快；短时间资源翻倍 |
| Canary（金丝雀） | 先给小比例流量，看指标再扩大 | 坏版本影响面小；需要可靠指标 |

### 让发布自己判断好坏

canary 的关键是**拿新版本和同一时段的旧版本比**，而不是和昨天比，因为流量本身在变。

```python
def decide(old, new, min_requests=500):
    (ok_req, ok_err), (new_req, new_err) = old, new
    if new_req < min_requests:
        return "样本不足，继续观察"
    base, canary = ok_err / ok_req, new_err / new_req
    if canary > max(2 * base, base + 0.005):
        return "回滚"
    return "扩大流量"

print(decide((95_000, 190), (120, 3)))
print(decide((95_000, 190), (5_000, 11)))
print(decide((95_000, 190), (5_000, 90)))
```

三行输出依次是 `样本不足，继续观察`、`扩大流量`、`回滚`。阈值是示例，真实系统还要看延迟和业务指标，见[可观测性](observability.md)。

### 能不能回滚，取决于数据

代码换回旧版很容易，**数据和消息不会跟着退回去**。新版本写了旧版本读不懂的字段或格式，回滚就会出错。滚动发布期间新旧版本同时运行，也有同样要求。常用做法是 **expand and contract**（先扩后缩），例如把 `name` 拆成两列：

1. 加新列（旧代码不受影响）。
2. 发布：同时写新旧两处，仍读旧的。
3. 回填历史数据。
4. 发布：改读新列。
5. 发布：停写旧列，列先保留。
6. 确认稳定后删除旧列。

每一步单独发布，前五步里任意一步退回上一步都能工作；删列无法靠回滚代码撤销，所以单独放在最后。

**Feature flag**（功能开关）把“部署代码”和“打开功能”分开：代码先上线但关闭，出问题直接关开关。开关用完要删，否则分支组合越来越多。

### 流水线里的安全和顺序

流水线手里有部署权限，本身就是攻击目标。密钥放在 CI 的 secret 存储里，不写进仓库；来自外部贡献者的 PR 不应拿到生产密钥；部署用的身份只给部署需要的权限。

同一个服务的两次发布要排队，否则旧版本可能后完成、盖掉新版本。每次部署记录“哪个版本、谁触发、什么时间”，出事故时这是第一个要查的东西。

发布完成不等于结束。部署后自动跑几条冒烟测试（smoke test，只验证最关键的路径能走通），再盯一段时间错误率和延迟。有些问题要到流量高峰或定时任务运行时才出现，所以“上线后多久算稳定”应当事先约定，回滚命令也要事先演练过，而不是事故当晚第一次敲。

## 取舍

| 得到 | 付出 |
|---|---|
| 小步发布，故障容易定位 | 要维护流水线和测试 |
| 自动回滚缩短影响时间 | 需要可信指标，低流量服务样本不够 |
| 兼容式迁移可回退 | 一个改动要分几次发布 |

不要为个人小项目搭复杂流水线：PR 上跑测试，加一个可回到上一版本的部署脚本就够了。

## 工业应用

- AWS CodeDeploy 提供预定义的分批配置，例如 [Lambda 和 ECS 上先切 10% 流量、几分钟后切剩余部分](https://docs.aws.amazon.com/codedeploy/latest/userguide/deployment-configurations.html)，也支持线性和一次性全量。
- 数据库、基础设施的变更同样可以进流水线，见[基础设施即代码](infrastructure-as-code.md)。
- LLM 应用里，改提示词或换模型也是发布，需要同样的门禁，用[评测](llm-evaluation.md)代替部分断言。

## 理解检查

1. 为什么构建一次、到处部署同一产物，比每个环境各自构建好？
   答：各自构建可能拿到不同依赖版本，测过的和上线的就不是同一个东西。
2. 新版本给订单状态增加了值 `PARTIAL`，上线后要回滚，可能出什么事？
   答：已经写入的 `PARTIAL` 旧代码不认识，读取时报错或处理错。应先发布能读它的版本，再发布会写它的版本。
3. canary 只分到 120 个请求、3 个错误，能下结论吗？
   答：很难。样本太小，比例波动大，应继续观察或加大流量。
4. 迁移场景：一个每天只有几百请求的内部工具，还适合做 canary 吗？
   答：指标样本不够。更实际的是充分的自动测试、feature flag 给少数人先用、保证一键回滚。

## 练习

给任意一个小 Python 仓库加上面的 workflow。完成标准：故意写一个失败的测试，PR 上显示红色；修好后变绿；能说出如果合并后发现问题，用哪条命令或哪个步骤回到上一版本。

## 深入：延伸阅读

Google SRE Workbook 的 [Canarying Releases](https://sre.google/workbook/canarying-releases/) 和 AWS Builders' Library 的 [Ensuring rollback safety during deployments](https://aws.amazon.com/builders-library/ensuring-rollback-safety-during-deployments) 分别深入讲 canary 评估和回滚兼容。
