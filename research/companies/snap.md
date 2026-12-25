# Snap

调研日期 2026-12-22 ｜ SNAP

> Snapchat 靠广告和订阅赚钱。工程重点是手机端实时图像处理、推荐和 AR。

## 1. 商业模式与客户

- 2026 Q3 营收 $1.722B，同比 14%；日活 4.95 亿（[SEC](../sources/sec-financials.md)）。增长主要由订阅贡献，广告只增长约 4%（第三方：[PPC Land](https://ppc.land/snap-ad-revenue-gains-4-as-subscriptions-supply-74-of-q3-growth/)）。
- **怎么赚钱**：广告与 Snapchat+ 订阅。
- **谁付费**：广告主为年轻用户付费，重度用户为额外功能付费。

## 2. 产品、架构与工程难点

| 产品或系统 | 解决的问题 | 工程难点与做法 |
|---|---|---|
| 相机与 AR | 手机上实时处理图像 | 端侧模型、功耗、设备碎片化 |
| 广告与推荐 | 广告效果落后于大平台 | 归因信号减少后的转化预测 |
| Specs | AR 眼镜的新平台 | 显示、续航、空间理解 |

## 3. 壁垒、竞争与公司规模

- **壁垒**：亲密好友关系、AR 创作者工具。
- **竞争**：Instagram、TikTok、Meta 智能眼镜。
- **规模差异**：同时投入社交、广告和硬件，资源压力高于更大的竞争者。

## 4. 招聘方式与团队问题

- SWE 为 **General Hiring**，ML 按方向招聘，JD 对具体团队描述较少。

## 5. 哪些能力更耐久

- **更可能保持高门槛**：端侧图形与模型、实时媒体、广告因果衡量。
- **更容易被自动化**：简单滤镜、常规广告素材。

## 6. 还不清楚的

Specs 实际销量；实习团队划分。

## 7. 岗位样本

<!-- jobs:Snap -->
实习样本 2 份（集中招聘后匹配团队 1，按技术方向招聘 1）；New Grad 0 份；有经验岗位对照样本 0 份。

| Job ID | 岗位 | 对应团队或产品 | 实际工作 | 学历 | 周期 | 状态 |
|---|---|---|---|---|---|---|
| JOB-SNAP-001 | [Software Engineer Intern, Summer 2027](https://snapchat.wd1.myworkdayjobs.com/sourced/job/Los-Angeles-California/Software-Engineer-Intern--Summer-2027_H127SWEI) | Snap 工程团队 | 高性能代码与产品功能 | BS/MS | Summer 2027 | Open |
| JOB-SNAP-002 | [Machine Learning Engineer Intern, Summer 2027](https://snapchat.wd1.myworkdayjobs.com/sourced/job/Los-Angeles-California/Machine-Learning-Engineer-Intern--Summer-2027_H127SWEMLEI) | Snap ML | 用户与广告模型 | BS/MS | Summer 2027 | Open |
<!-- /jobs -->
