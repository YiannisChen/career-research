---
slug: cloud-iam
title: IAM and Secrets
zh: IAM 与密钥管理
kind: lesson
short: 用身份和策略决定谁能对哪个云资源做什么，并避免长期密钥散落在代码里
importance: core
difficulty: 2
depth: L3
depth_why: 能为一个服务写出最小权限、用角色代替长期密钥，并排查 access denied
prerequisites: [authn-authz, cloud-service-models]
related: [agent-permissions-sandbox, cloud-networking, ci-cd]
capabilities: [CAP-08]
refs: []
sources:
  - https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html
  - https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html
  - https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_switch-role-ec2.html
  - https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html
  - https://docs.github.com/en/actions/concepts/security/openid-connect
  - https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html
  - https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html
checked: 2026-12-27
---

## 是什么

**IAM（Identity and Access Management，身份与访问管理）** 是云的权限系统。每一个 API 请求都要回答：**谁**（principal，主体）要对**哪个资源**做**什么动作**，在**什么条件**下，允许吗。密钥管理则处理另一件事：程序需要的密码、令牌、加密密钥放在哪里。认证与授权的通用概念见[认证与授权](authn-authz.md)。

## 为什么需要

一个图片服务需要读写一个桶。最顺手的做法是生成一对访问密钥，写进配置文件，提交到仓库。几周后仓库被公开，扫描机器人很快就能找到它。如果这对密钥属于管理员账号，对方能开昂贵的虚拟机、删数据库。同一个泄露，**权限多大、有效多久**决定了损失多大。

## 最简单的办法

一个账号，一把管理员密钥，所有人和所有服务共用。

## 它哪里不够

- **爆炸半径大**：任何一处泄露等于全部失守。
- **长期有效**：不主动撤销就一直能用。
- **无法追责**：日志里所有操作都是同一个身份。
- **不敢轮换**：换一次要改所有地方。

## 怎么工作

### 策略：默认拒绝

```json
{
  "Effect": "Allow",
  "Action": ["s3:GetObject", "s3:PutObject"],
  "Resource": "arn:aws:s3:::example-photos/uploads/*"
}
```

ARN（Amazon Resource Name）是 AWS 资源的全局名字。判断规则的核心是三句：**默认拒绝；有 Allow 才可能放行；任何地方的显式 Deny 胜过 Allow。** 下面是一个极简模型，省略了条件、资源策略、组织级策略和权限边界：

```python
from fnmatch import fnmatchcase

policies = [
    ("Allow", "s3:*",            "photos/*"),
    ("Deny",  "s3:DeleteObject", "photos/originals/*"),
]

def decide(action, resource):
    hits = [effect for effect, a, r in policies
            if fnmatchcase(action, a) and fnmatchcase(resource, r)]
    if "Deny" in hits:
        return "拒绝（显式 Deny）"
    return "允许" if "Allow" in hits else "拒绝（默认）"

print(decide("s3:GetObject", "photos/thumbs/1.jpg"))
print(decide("s3:DeleteObject", "photos/originals/1.jpg"))
print(decide("dynamodb:GetItem", "users"))
```

输出：`允许`、`拒绝（显式 Deny）`、`拒绝（默认）`。

真实系统里还有组织级的上限策略和权限边界：它们只限定最多能做什么，通常需要各层都允许。

### 角色：不发长期密钥

**Role（角色）** 是一组权限，本身没有密码或长期访问密钥。被信任的主体“扮演”（assume）它时，拿到一组**临时凭证**，过期作废。

```mermaid
sequenceDiagram
  participant App as 应用进程
  participant Env as 运行环境
  participant S3 as S3
  App->>Env: 请求角色凭证
  Env-->>App: 临时凭证
  App->>S3: 用凭证签名的请求
  S3-->>App: 检查策略后返回
```

虚拟机、容器和函数都可以绑定角色，SDK（Software Development Kit，开发工具包）自动获取并刷新凭证，代码里一行密钥都不用写。同样的思路用于 [CI/CD](ci-cd.md)：GitHub Actions 可以通过 OIDC（OpenID Connect，一种身份令牌协议）向云换取短期令牌，不必把长期密钥存进仓库设置。配置信任关系时要限定具体的仓库和分支，否则别人的流水线也可能扮演你的角色。

### 给图片服务配权限走一遍

还是开头那个服务。它实际做的事只有两件：处理上传目录里的图片，把缩略图写到另一个目录。于是：

1. 建一个只给这个服务用的角色，不和别的服务共用。
2. 允许 `s3:GetObject`，资源限定 `uploads/*`；允许 `s3:PutObject`，资源限定 `thumbs/*`。
3. 不给删除，不给列出所有桶，不给改桶策略。
4. 信任关系写明只有运行它的那类计算资源能扮演这个角色。

现在即使服务有漏洞被接管，攻击者能读到的只是上传目录，写得到的只是缩略图目录，删不掉任何东西。这就是**最小权限（least privilege）**：不是“尽量少给”的态度，而是对着服务的实际调用逐条列出。漏了一项会在测试中报 access denied，补上即可。

### 密钥和加密

有些秘密没法换成角色，比如第三方 API key。放进专门的服务（如 AWS Secrets Manager）：运行时按权限读取、可以轮换、有访问记录。环境变量比写进代码好，但会出现在进程信息、崩溃转储和调试日志里。

加密大量数据时常用 **envelope encryption（信封加密）**：用一把数据密钥加密数据，再用密钥管理服务 KMS（Key Management Service）里的主密钥加密这把数据密钥，两者的密文一起存。好处是大数据不用送进 KMS，撤销主密钥的使用权限就等于读不出数据。

### 排查 access denied

依次确认：**实际用的是哪个身份**（常常不是你以为的那个，本地有旧凭证）；请求的确切 action 和 resource ARN；有没有显式 Deny 或上层限制；条件是否满足。不要用“先给 `*` 权限”绕过：这个临时改动往往永远留下。

## 取舍

| 得到 | 付出 |
|---|---|
| 最小权限缩小事故范围 | 前期要摸清服务真正调用了什么，漏一项就报错 |
| 临时凭证泄露后很快失效 | 要配置信任关系；本地开发流程多一步 |
| 集中存密钥，可轮换可审计 | 启动时多一个依赖，需要缓存和失败处理 |

## 工业应用

- **AWS IAM**：[策略判定逻辑](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html)、[角色与临时凭证](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html)、[EC2 上的角色](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_switch-role-ec2.html)、[最佳实践](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)。
- [GitHub Actions 的 OIDC](https://docs.github.com/en/actions/concepts/security/openid-connect)。
- [AWS Secrets Manager](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html)、[KMS 概念](https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html)。
- 跨领域：agent 调工具时也要问同样的问题——它以谁的身份、能动哪些资源、哪些动作要人批准，见[权限、审批与沙箱](agent-permissions-sandbox.md)。

## 理解检查

1. 一个策略 Allow 了 `s3:*`，另一个 Deny 了删除。能删吗？
   答：不能。显式 Deny 胜过任何 Allow，和书写顺序无关。
2. 临时凭证也可能被偷，为什么仍比长期密钥好？
   答：过期后失效，可用窗口小；每次扮演有记录；不需要分发和手工轮换。
3. 应用本地运行正常，部署后 access denied。先查什么？
   答：部署环境实际使用的身份。本地用的是你个人的高权限凭证，线上是服务角色，缺的权限本地暴露不出来。
4. 迁移场景：让 AI agent 帮你整理云上日志。给它什么权限？
   答：单独的角色，只读指定日志资源，短有效期；删除和修改不给，需要时走人工审批。

## 练习

给上面的极简模型加上 `Condition`（例如只在请求带 `tls=True` 时允许），写至少六个测试用例，包含默认拒绝、显式 Deny 胜出和条件不满足三类。**做完的标准**：测试全部通过，并能说出你的模型比真实 IAM 少了哪些策略层（至少两个）。
