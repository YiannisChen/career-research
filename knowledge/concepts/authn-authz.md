---
slug: authn-authz
title: Authentication and Authorization
zh: 认证与授权
kind: lesson
short: 认证回答“你是谁”，授权回答“你能对这个对象做什么”
importance: core
difficulty: 2
depth: L3
depth_why: 能为一个服务选会话或 token 方案，在每个对象访问处做授权，并指出常见漏洞
prerequisites: [http]
related: [cloud-iam, tls, agent-permissions-sandbox, api-design]
capabilities: [CAP-08]
refs: [RES-GEN-15]
sources:
  - https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps
  - https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-tokens-with-identity-providers.html
  - https://docs.aws.amazon.com/IAM/latest/UserGuide/intro-structure.html
  - https://www.servicenow.com/docs/r/platform-security/access-control/exploring-access-control-list.html
  - https://www.notion.com/help/custom-agents-sharing-and-permissions
checked: 2026-12-27
---

## 是什么

**Authentication**（认证，常缩写 authn）：确认请求来自谁。**Authorization**（授权，authz）：决定这个身份能不能对这个对象做这个操作。两件事分开做、分开出错。

## 为什么需要

文档服务里，用户 A 打开 `/docs/1001` 看到自己的文档。A 把地址改成 `/docs/1002`，看到了别人的合同。系统确认了 A 是 A（认证正确），却没问“A 能看 1002 吗”（授权缺失）。这类问题叫**越权访问**。

## 最简单的办法

数据库存用户名和密码；每个请求带上密码；页面上只显示用户自己的链接。

## 它哪里不够

- 密码明文存储，数据库一泄露，所有账户连同他们在别处复用的密码一起丢。
- 每个请求带密码，暴露机会多，也无法单独让某个设备下线。
- 隐藏链接不是权限控制，请求可以手工构造。

## 怎么工作

### 密码：只存慢哈希

存 `哈希(随机盐 + 密码)`。**盐**（salt，每个用户一个随机串）让相同密码得到不同结果；哈希函数要故意**慢**且费内存，让批量猜测变贵。用现成的库和算法（Argon2id、scrypt、bcrypt），不要自己设计，参数参考 [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)。

### 登录之后：会话或 token

| | Server session | 签名 token（如 JWT） |
|---|---|---|
| 客户端拿到 | 随机 session id | 带内容和签名的串 |
| 服务端校验 | 查会话存储 | 验签名和过期时间，不必查库 |
| 立即吊销 | 删记录即可 | 难；靠短有效期或黑名单 |

JWT（JSON Web Token）的内容只是 base64url 编码，**任何拿到的人都能读**，签名只防篡改。AWS Cognito 文档就说明它的 [ID token 和 access token 可以解码成明文 JSON，并用 refresh token 换取新 token](https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-tokens-with-identity-providers.html)。浏览器里会话放在带 `HttpOnly`、`Secure`、`SameSite` 属性的 cookie 中，并且全程走 [TLS](tls.md)。

```python
import hashlib, hmac, json, base64, os

def hash_pw(pw, salt=None):
    salt = salt or os.urandom(16)
    return salt, hashlib.scrypt(pw.encode(), salt=salt, n=2**12, r=8, p=1)

salt, stored = hash_pw("correct horse")
print(hmac.compare_digest(hash_pw("correct horse", salt)[1], stored))

KEY = b"demo-only-secret"
def sign(claims):
    body = base64.urlsafe_b64encode(json.dumps(claims).encode())
    return body + b"." + hmac.new(KEY, body, "sha256").hexdigest().encode()

def verify(token, now):
    body, mac = token.split(b".")
    if not hmac.compare_digest(mac, hmac.new(KEY, body, "sha256").hexdigest().encode()):
        return "签名错误"
    claims = json.loads(base64.urlsafe_b64decode(body))
    return "过期" if claims["exp"] < now else claims["sub"]

t = sign({"sub": "alice", "exp": 100})
forged = base64.urlsafe_b64encode(b'{"sub": "admin", "exp": 100}') + b"." + t.split(b".")[1]
print(verify(t, 50), verify(t, 200), verify(forged, 50))
```

输出 `True`，然后 `alice 过期 签名错误`。这是为说明原理写的简化版，不是 JWT 格式，scrypt 参数也偏小；实际项目用成熟库。

### 让第三方代你做事：OAuth 和 OIDC

一个应用想读你的 GitHub 仓库，不应该拿到你的 GitHub 密码。**OAuth 2.0** 的授权码流程：

```mermaid
sequenceDiagram
  participant U as 用户
  participant App as 第三方应用
  participant S as 授权服务器
  U->>App: 点“连接账号”
  App->>S: 跳转, 带 client_id 和 scope
  U->>S: 登录并同意
  S->>App: 回调带一次性 code
  App->>S: code + 应用凭证
  S->>App: access token
```

`scope` 限定拿到的权限范围。GitHub 文档描述了[网页应用的授权码流程和给无浏览器程序用的 device flow](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps)。OAuth 解决“授权第三方访问”；要用它**登录**，还需要 OIDC（OpenID Connect）在上面补一个身份声明 ID token。手机和单页应用还应使用 PKCE（Proof Key for Code Exchange），防止 code 被截走后兑换。

### 授权：在哪里、按什么判断

| 模型 | 判断依据 | 例子 |
|---|---|---|
| RBAC（基于角色） | 用户有什么角色 | 管理员可删任何文档 |
| ABAC（基于属性） | 用户、对象、环境的属性 | 同部门且文档未归档 |
| ReBAC（基于关系） | 用户与对象的关系链 | 所在文件夹的编辑者 |

三条规则比选模型更重要：**默认拒绝**；**在服务端每次访问对象时检查**，列表查询也要按权限过滤；权限逻辑集中在一处，例如 `can(user, action, doc)`，不要散在各接口里。多租户系统里每条查询都带租户条件，数据库的行级安全可以作第二道防线。

服务之间同样需要身份，用短期凭证代替写死在代码里的长期密钥，见[云 IAM](cloud-iam.md)。

### 浏览器带来的两个攻击面

**CSRF**（Cross-Site Request Forgery，跨站请求伪造）：浏览器会自动带上 cookie，恶意网站可以诱导你的浏览器向银行发“转账”请求。用 `SameSite` cookie 属性，并让写请求带一个别的站点拿不到的 token。

**XSS**（Cross-Site Scripting，跨站脚本）：把用户输入原样放进页面，别人的脚本就在你的域名下运行，能以你的身份操作。输出时做转义；`HttpOnly` 让脚本读不到会话 cookie，但挡不住脚本直接发请求。

登录接口本身还要[限流](rate-limiting.md)，对连续失败的账户或来源减速，避免拿泄露的密码表批量尝试。关键操作（改密码、转账）要求重新认证或 MFA（Multi-Factor Authentication，多因素认证），并写审计日志：谁、何时、对哪个对象、做了什么、结果如何。

## 取舍

| 选择 | 得到 | 付出 |
|---|---|---|
| 短有效期 token | 泄露窗口小 | 要做刷新逻辑 |
| 无状态 token | 服务易扩展 | 撤权不能立即生效 |
| 缓存权限结果 | 快 | 撤权后短时间仍放行 |
| 细粒度权限 | 最小授权 | 难理解、难审计 |

## 工业应用

- **AWS IAM**：没有允许即拒绝，并且[任何策略里的显式 deny 优先于 allow](https://docs.aws.amazon.com/IAM/latest/UserGuide/intro-structure.html)。
- **ServiceNow**：访问一条记录要[同时通过匹配到的表级和字段级 ACL（Access Control List，访问控制列表）；空的 ACL 视为拒绝，但没有任何 ACL 匹配时会放行](https://www.servicenow.com/docs/r/platform-security/access-control/exploring-access-control-list.html)（文档说明默认 ACL 覆盖了几乎所有记录操作）。“默认拒绝”在具体产品里的含义要读清楚。
- **Notion Custom Agent**：[用 agent 自己的访问权限回答，不是触发者的权限](https://www.notion.com/help/custom-agents-sharing-and-permissions)，文档提醒这可能露出触发者本来看不到的内容。更保守的设计是取 agent 与触发者权限的交集。这类问题见 [Agent 权限与沙箱](agent-permissions-sandbox.md)。

## 理解检查

1. 前端隐藏了“删除”按钮，为什么还要后端检查？
   答：请求可以绕过页面直接发送，前端只是体验，不是边界。
2. JWT 里能放用户的身份证号吗？
   答：不该。内容只是编码，不是加密，持有者和中间记录日志的人都能读。
3. 员工离职后，他的 1 小时有效 token 还能用多久？怎么缩短？
   答：最长到过期。缩短有效期、吊销 refresh token，敏感操作再查一次当前状态或黑名单。
4. 迁移场景：做一个企业文档问答（[RAG](rag.md)），权限放在哪一步？
   答：检索时就按提问者权限过滤文档，不能把无权内容交给模型再要求它保密；缓存的答案也要按权限区分。

## 练习

写一个 `can(user, action, doc)`：所有者可读写删，同团队可读，管理员可删，其他拒绝。完成标准：有一张“角色 × 操作”的测试表，包含未知角色和未知操作（都应拒绝），以及“列表接口只返回可读文档”的测试。
