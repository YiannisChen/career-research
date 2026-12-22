# 数据源与限制记录

调研日期 2026-12-22

## 方法

- 官方招聘站、财报、论文、工程博客优先。
- 公开网页有时返回较早的缓存。招聘状态以当天在浏览器中看到的官方页面为准。
- 本仓库保存摘要和链接，不复制 JD 或文章全文。

## 主要来源

| 类型 | 来源 |
|---|---|
| 财报 | [ServiceNow Q3 2026](https://www.sec.gov/Archives/edgar/data/0001373715/000137371526000095/erq3fy262.htm)、[ServiceNow FY2025 10-K](https://www.sec.gov/Archives/edgar/data/1373715/000137371526000007/now-20251231.htm)、[Adobe Q4 FY26](https://www.sec.gov/Archives/edgar/data/0000796343/000079634326000177/adbeex991q426.htm)、[Adobe FY25 10-K](https://www.adobe.com/cc-shared/assets/investor-relations/pdfs/adbe-10k-fy25-final.pdf) |
| 论文 | [Lakebase, PVLDB 2026](https://www.vldb.org/pvldb/vol19/p4385-pandis.pdf)、[EnterpriseOps-Gym](https://arxiv.org/pdf/2603.13594) |
| 招聘 | [Databricks Greenhouse](https://boards-api.greenhouse.io/v1/boards/databricks/jobs)、[ServiceNow Careers](https://careers.servicenow.com/jobs/)、[Adobe Careers](https://careers.adobe.com/us/en/search-results) |

其余来源在各报告对应数据旁。

## 互相矛盾或容易误读的信息

| 主题 | 差异 | 处理 |
|---|---|---|
| Adobe MLE Intern 日期 | 第三方 09-01；官网列表 10-01 | 都保留 |
| ServiceNow 实习日期 | 第三方约 10-13；官网现为 10-29 | 推测与招聘站迁移有关 |
| Databricks `first_published` | 2027 实习显示 2023 年 | ID 复用，不当作开放日期 |
| EnterpriseOps-Gym 最高分 | 论文 37.4%（Claude Opus 4.5），GitHub README 45.9%（Claude Opus 4.6） | 模型版本不同，两个数字都有效 |

## 未取得的信息

- 一亩三分地登录后的正文；部分 Glassdoor 页面拒绝访问。
- 没有使用 LinkedIn、Blind、YouTube 或你的登录状态。官方来源已能覆盖本轮 JD。
- 没有逐字听取 earnings call，相关内容来自财报与媒体转述。
- 三家公司的转正率、referral 效果、团队匹配规则和实习 Sponsorship 政策。
- 获得 Offer 者的完整简历与项目代码。
