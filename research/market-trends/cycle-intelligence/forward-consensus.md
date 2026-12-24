# 2027–2029 机构宏观预测（RQ2）

数据截至 2026-12-23。完整台账：[forecasts.csv](../../../data/cycle-intelligence/forecasts.csv)。

## 摘要

1. **当前是加息周期。** Fed 在 2026-09 和 2026-12 各加息 25 个基点，目标区间为 4.00%–4.25%。
2. **FOMC 中位数显示 2027 年末 4.6%、2028 年末 4.1%、2029 年末 3.6%。** 与 9 月相比，2027 年上调 0.5 个百分点，2028 年上调 0.2 个百分点。
3. **2028 Summer 实习的主要招聘期是 2027 年 8 月至 10 月，正好在预测的利率高点附近。** 即使预测全部准确，降息也来不及影响这一轮招聘。
4. **没有找到任何卖方机构的 2029 年公开利率预测。** 台账写 Unknown，没有外推。
5. 3 年期 FOMC 预测的历史平均绝对误差为 2.2 个百分点，2029 年的 3.6% 不能当成计划依据。

![政策利率预测](charts/09-policy-rate-forecasts.png)

## 政策利率

不同口径分列，不混合平均。

| 来源 | 口径 | 日期 | 2027 | 2028 | 2029 |
|---|---|---|---|---|---|
| [FOMC 中位数](https://www.federalreserve.gov/monetarypolicy/fomcprojtabl20261209.htm) | 年末目标中点 | 2026-12-09 | 4.6 | 4.1 | 3.6 |
| [FOMC 中位数，上一期](https://www.federalreserve.gov/monetarypolicy/fomcprojtabl20260916.htm) | 年末目标中点 | 2026-09-16 | 4.1 | 3.9 | 3.6 |
| [CBO](https://www.cbo.gov/publication/63032) | Q4 平均有效利率 | 2026-12-07 | 4.4 | 4.2 | 4.1 |
| [市场隐含](https://condoredge.com/central-banks/fedwatch)，第三方计算 | 会议后隐含利率 | 2026-12-23 | 4.61（4 月会议后） | 终点 4.76，日期未列 | Unknown |
| 14 家卖方中位数 | 2027 年动作后的区间中点 | 2026-12-10 | 4.50（3.63–4.88） | 只有 2 家有数字 | Unknown |

市场价格含风险溢价，不是纯预测。没有直接读取 CME FedWatch。

## 卖方机构

| 机构 | 2027 年 | 2028 年 | 2029 年 | 与之前相比 |
|---|---|---|---|---|
| J.P. Morgan | 1 月、3 月加息，至 4.50–4.75 | Unknown | Unknown | 与 [12-07 展望](https://www.jpmorgan.com/insights/global-research/outlook/market-outlook) 的终点一致 |
| Goldman Sachs | 3 月加息，11 月降息，年内净变化为零 | 3.25–3.50，来自 [11-13 展望](https://www.goldmansachs.com/insights/articles/the-global-economy-is-forecast-to-grow-2-point-8-percent-in-2027-as-oil-prices-decline) | Unknown | 首次降息由 2027-12 提前到 11 月 |
| Morgan Stanley | 1、3、4 月加息，至 4.75–5.00 | 「温和降息」，无数字 | Unknown | 终点比 [11-18 展望](https://www.morganstanley.com/insights/articles/global-economic-outlook-2027) 高 50 个基点 |
| UBS | 1 月、3 月加息，至 4.50–4.75 | Unknown | Unknown | 财富管理部门 [12-11 上调](https://finance.yahoo.com/economy/policy/articles/ubs-sees-further-fed-tightening-090937030.html)，与研究部门合并计为一家 |
| Barclays | 1 月、3 月加息，至 4.50–4.75 | [9、11 月降息](https://finance.yahoo.com/economy/policy/articles/barclays-sees-fed-hiking-rates-051949783.html)，推算年末 4.00–4.25 | Unknown | 新增 3 月加息 |

2027 年列来自 [Reuters 汇总](https://www.freedom969.com/business/factbox-wall-st-brokerages-expect-fed-to-raise-rates-in-2027-as-inflation-persists)，为二手来源；原表没有写明是否为年末值。Citi 是最明显的反方，预计 2027 年净降息 75 个基点。

## 增长、通胀和失业

| 变量 | 来源与口径 | 2027 | 2028 | 2029 |
|---|---|---|---|---|
| 实际 GDP | FOMC，Q4/Q4 | 2.5 | 2.2 | 2.3 |
| | CBO，Q4/Q4 | 2.2 | 2.2 | 2.0 |
| | [SPF](https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/spf-q4-2026)，年均，32 位预测者 | 2.3 | 2.1 | 2.2 |
| | Morgan Stanley，口径未注明 | 2.5 | 2.7 | Unknown |
| | J.P. Morgan，约数 | 2.0 | Unknown | Unknown |
| 核心 PCE | FOMC，Q4/Q4 | 2.7 | 2.3 | 2.0 |
| | CBO，Q4/Q4 | 2.5 | 2.2 | 2.1 |
| | SPF，Q4/Q4 | 2.5 | 2.2 | Unknown |
| 失业率 | FOMC，Q4 平均 | 4.2 | 4.2 | 4.2 |
| | CBO，Q4 平均 | 4.0 | 4.1 | 4.1 |
| | SPF，年均 | 4.3 | 4.2 | 4.3 |

机构共识是平稳增长、失业率基本不变，**没有预测一次明显的就业复苏**。CBO 预计 2027–2029 年月均新增就业只有 4.4 万至 4.7 万，原因包括劳动力增长放慢。SPF 给出 2027Q4 单季 GDP 为负的概率为 21.8%。

2026-11 核心 PCE 同比为 3.4%，仍高于 2% 目标。[派生，[PCEPILFE](https://fred.stlouisfed.org/series/PCEPILFE)]

## 预测本身有多准

用 2015–2025 年各次 12 月 SEP 对照后来的年末实际利率：

| 预测期 | 次数 | 平均绝对误差 | 最大误差 |
|---|---|---|---|
| 1 年 | 11 | 0.80 pp | 3.48 pp |
| 2 年 | 10 | 1.62 pp | 4.28 pp |
| 3 年 | 9 | 2.19 pp | 5.28 pp |

样本包含疫情和 2022 年通胀，误差可能高于平时。明细见 [sep_track_record.csv](../../../data/cycle-intelligence/sep_track_record.csv)。

## 反证与局限

- 若通胀回落比预期快，Goldman 与 Citi 的较低路径可能成立。若能源价格再次上升，Morgan Stanley 的较高路径更可能。
- 卖方原始研报多数只对客户开放，因此只使用公开网页和 Reuters 转述。
- SPF 的调查早于 12 月加息，页面没有利率路径。
- 市场隐含利率来自第三方，方法不公开。

## 结论

RQ2：P0 已完成，2029 年卖方缺口保留。原 thesis 中「Fed 中期利率预期回落」的前提**在 2026 年 9 月到 12 月之间已经反转**。结合 [回测](macro-labor-backtest.md)，即使利率在 2028 年下降，也不能据此推出招聘恢复。

## 下一步

2027-03 的 SEP 发布后追加一个版本，不覆盖本期记录。
