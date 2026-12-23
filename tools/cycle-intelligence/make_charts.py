"""Charts from the panel and the result tables. Static PNG, light surface, one y axis per panel."""
import numpy as np, pandas as pd
import logging, matplotlib; matplotlib.use("Agg"); logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from build_panel import load_panel
from series import CHARTS, OUT

C = ["#257de0", "#00b894", "#f47230"]; INK, SUB, GRID, SURF = "#191919", "#666666", "#e6e6e6", "#ffffff"
cjk = [f.name for f in fm.fontManager.ttflist if any(k in f.name for k in ("Noto Sans CJK", "WenQuanYi", "PingFang", "Microsoft YaHei"))]
plt.rcParams.update({"font.family": cjk[:1] + ["DejaVu Sans"], "axes.unicode_minus": False, "figure.facecolor": SURF, "axes.facecolor": SURF, "axes.edgecolor": GRID, "axes.labelcolor": SUB, "xtick.color": SUB, "ytick.color": SUB,
                     "text.color": INK, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": .8, "lines.linewidth": 2, "font.size": 10, "text.parse_math": False, "axes.titlesize": 11, "axes.titlelocation": "left", "legend.frameon": False})

def shade(ax, rec):
    r = rec.fillna(0); on = r.index[(r == 1) & (r.shift(1, fill_value=0) == 0)]; off = r.index[(r == 1) & (r.shift(-1, fill_value=0) == 0)]
    for a, b in zip(on, off): ax.axvspan(a, b, color="#d9d8d2", lw=0, alpha=.6)

def save(fig, name, title, src):
    fig.suptitle(title, x=.01, ha="left", fontsize=13, fontweight="bold"); fig.text(.01, .005, src, fontsize=8, color=SUB, ha="left", va="bottom")
    fig.tight_layout(rect=(0, .02 + .02 * src.count("\n"), 1, .97)); fig.savefig(CHARTS / f"{name}.png", dpi=160); plt.close(fig)

def yoy(p, k): return 100 * (np.log(p[k]) - np.log(p[k].shift(12)))

def main():
    CHARTS.mkdir(parents=True, exist_ok=True); p = load_panel(); a = p["1990":]
    fig, ax = plt.subplots(3, 1, figsize=(10, 9), sharex=True)
    ax[0].plot(a.FEDFUNDS, color=C[0]); ax[0].set_title("联邦基金有效利率，%")
    ax[1].plot(yoy(p, "CES6054150001")["1991":], color=C[0], label="计算机系统设计"); ax[1].plot(yoy(p, "PAYEMS")["1991":], color=C[2], label="全部非农"); ax[1].axhline(0, color=SUB, lw=.8); ax[1].legend(ncol=2, loc="lower right", bbox_to_anchor=(1, .98)); ax[1].set_title("雇员人数同比，对数 %")
    ax[2].plot(a.JTS540099HIR.rolling(3).mean(), color=C[0], label="专业与商业服务"); ax[2].plot(a.JTSHIR.rolling(3).mean(), color=C[2], label="全部非农"); ax[2].legend(ncol=2, loc="lower right", bbox_to_anchor=(1, .98)); ax[2].set_title("JOLTS 招聘率（hires），占雇员 %，3 个月平均，2001 年起")
    for x in ax: shade(x, a.USREC)
    save(fig, "01-rates-vs-tech-labor", "降息不等于科技就业回升：1990–2026", "月度，季调（利率除外），截至 2026-11（JOLTS 2026-10）。灰色为 NBER 衰退。来源：Fed、BLS、NBER，经 FRED。\n计算机系统设计为 NAICS 5415 全部职业，不等于软件工程师。")

    fig, ax = plt.subplots(2, 1, figsize=(10, 6.6), sharex=True)
    ax[0].plot(a.FEDFUNDS["2000":], color=C[0]); ax[0].set_title("联邦基金有效利率，%")
    m = lambda k: a[k].rolling(12, min_periods=11).mean()["2000-12":]
    ax[1].plot(m("CGBD2024"), color=C[0], label="本科学历 20–24 岁"); ax[1].plot(m("UNRATE"), color=C[2], label="全体 16 岁以上"); ax[1].legend(ncol=2, loc="lower right", bbox_to_anchor=(1, .98)); ax[1].set_title("失业率，%，12 个月平均"); ax[1].set_ylim(0)
    for x in ax: shade(x, a.USREC["2000":])
    save(fig, "02-rates-vs-early-career", "2024-09 开始的降息没有带来年轻本科毕业生失业率回落", "月度，截至 2026-11；2025-10 因政府停摆缺值，用 11 个月平均。来源：BLS CPS、Fed，经 FRED。\n涵盖所有专业和国籍，不能代表国际 CS 硕士。")

    fig, ax = plt.subplots(3, 1, figsize=(10, 9), sharex=True); b = p["2020-02":]
    ax[0].plot(b.FEDFUNDS, color=C[0]); ax[0].set_title("联邦基金有效利率，%")
    ax[1].plot(b.SWE_POSTINGS, color=C[0], label="软件开发"); ax[1].plot(b.ALL_POSTINGS, color=C[2], label="全部岗位"); ax[1].axhline(100, color=SUB, lw=.8); ax[1].legend(ncol=2, loc="lower right", bbox_to_anchor=(1, .98)); ax[1].set_title("Indeed 岗位指数，2020-02-01 = 100")
    for k, c, l in (("CES6054150001", C[0], "计算机系统设计"), ("PAYEMS", C[2], "全部非农")): ax[2].plot(100 * b[k] / b[k].iloc[0], color=c, label=l)
    ax[2].axhline(100, color=SUB, lw=.8); ax[2].legend(ncol=2, loc="lower right", bbox_to_anchor=(1, .98)); ax[2].set_title("雇员人数，2020-02 = 100")
    save(fig, "03-postings-vs-payroll", "软件岗位广告自 2025-03 回升 32%，雇员人数同期下降 2.4%", "月均值，截至 2026-11。来源：Indeed Hiring Lab（CC BY 4.0）、BLS、Fed，经 FRED。\n岗位广告不是实际招聘；岗位指数只覆盖一个利率周期。")

    fig, ax = plt.subplots(figsize=(10, 5.6)); s = np.log(p.CES6054150001) * 100
    ev = pd.read_csv(OUT / "event_results.csv"); ev = ev[(ev.event == "first cut") & (ev.series == "CES6054150001")]
    ends = []
    for r in ev.itertuples():
        t0 = pd.Timestamp(r.date).to_period("M").to_timestamp(); q = s[t0 - pd.DateOffset(months=6): t0 + pd.DateOffset(months=24)] - s[t0]
        x = [(i.year - t0.year) * 12 + i.month - t0.month for i in q.index]; ax.plot(x, q, color=C[2] if r.recession_within_12m else C[0]); ends.append([q.iloc[-1], f"{t0:%Y-%m}", x[-1]])
    ends.sort(); 
    for i in range(1, len(ends)): ends[i][0] = max(ends[i][0], ends[i - 1][0] + 2.0)
    for y, l, x in ends: ax.text(x + .4, y, l, va="center", fontsize=9, color=SUB)
    ax.axvline(0, color=SUB, lw=.8); ax.axhline(0, color=SUB, lw=.8); ax.set_xlim(-6, 27); ax.set_xticks(range(-6, 25, 6)); ax.set_xlabel("距首次降息的月数"); ax.set_ylabel("相对首次降息当月，对数 %")
    ax.plot([], [], color=C[0], label="12 个月内无衰退"); ax.plot([], [], color=C[2], label="12 个月内进入衰退"); ax.legend(loc="upper left")
    save(fig, "04-first-cut-events", "六次首次降息后，计算机系统设计就业没有共同走势", "NAICS 5415 雇员人数，月度季调，1995–2026，n = 6 次事件。2019-08 的衰退由疫情触发。来源：BLS、Fed、NBER，经 FRED。")

    lg = pd.read_csv(OUT / "lag_results.csv"); fig, ax = plt.subplots(2, 1, figsize=(10, 8.4), sharex=True)
    for r, c, l in (("1990-2011", C[0], "1991–2011"), ("2012-19", C[1], "2012–19"), ("2022-26", C[2], "2022–26")):
        q = lg[(lg.predictor == "FEDFUNDS") & (lg.outcome == "CES6054150001") & (lg.regime == r)]; ax[0].plot(q.horizon, q.effect_estimate, color=c, label=l, marker="o", ms=5); ax[0].fill_between(q.horizon, q.CI_low.clip(-1, 1), q.CI_high.clip(-1, 1), color=c, alpha=.10, lw=0)
    ax[0].legend(ncol=3, loc="lower left"); ax[0].set_title("计算机系统设计雇员同比：三个时期的符号互相矛盾")
    q = lg[(lg.predictor == "FEDFUNDS") & (lg.outcome == "SWE_POSTINGS") & (lg.regime == "2022-26")]; ax[1].plot(q.horizon, q.effect_estimate, color=C[2], marker="o", ms=5); ax[1].fill_between(q.horizon, q.CI_low.clip(-1, 1), q.CI_high.clip(-1, 1), color=C[2], alpha=.12, lw=0); ax[1].set_title("软件岗位指数同比，2022–26：6 个月处相关很高，但只有一个周期，反向（−18 个月）同样很高")
    for x in ax: x.axhline(0, color=SUB, lw=.8); x.axvspan(-25, 0, color="#eeede8", lw=0, zorder=0); x.set_ylim(-1.05, 1.05); x.set_xlim(-25, 25); x.set_ylabel("相关系数 r")
    ax[1].set_xticks([-24, -18, -12, -6, 0, 6, 12, 18, 24]); ax[1].set_xlabel("h（月）：正值为利率变化领先，灰色区域为反向安慰剂检验")
    save(fig, "05-lag-correlations", "利率 12 个月变化与就业 12 个月变化的相关系数", "阴影为 95% 区间（Newey-West，自由度按不重叠年数），截断在 ±1。月度重叠窗口，n = 35–264。来源：Fed、BLS、Indeed。")

    oo = pd.read_csv(OUT / "oos_results.csv"); q = oo[(oo.outcome == "CES6054150001") & (oo["eval"] == "all")]; ms = ["No change", "Historical mean", "Momentum", "AR+Rate", "AR+2y", "AR+Credit", "AR+SLOOS", "AR+Rate+Credit+Growth", "Rate"]
    nm = {"No change": "零增长", "Historical mean": "历史均值", "Momentum": "沿用过去 12 个月增速", "AR+Rate": "AR + 利率", "AR+2y": "AR + 2 年期国债", "AR+Credit": "AR + 信用利差", "AR+SLOOS": "AR + 银行放贷标准", "AR+Rate+Credit+Growth": "AR + 全部宏观变量", "Rate": "只用利率"}
    fig, ax = plt.subplots(figsize=(10, 5.2))
    for i, h in enumerate((3, 6, 12)):
        v = [q[(q.horizon == h) & (q.model == m)].RMSE_vs_AR.iloc[0] for m in ms]; ax.plot(v, np.arange(len(ms)) + (i - 1) * .18, "o", color=C[i], ms=8, label=f"{h} 个月")
    ax.axvline(1, color=INK, lw=1); ax.text(1.01, -.75, "AR 基准 = 1", fontsize=9, color=SUB); ax.set_yticks(range(len(ms)), [nm[m] for m in ms]); ax.set_ylim(len(ms) - .5, -1); ax.grid(axis="x"); ax.grid(axis="y", visible=False); ax.set_xlabel("RMSE ÷ AR 模型 RMSE，大于 1 表示更差"); ax.legend(title="预测期", loc="center right")
    save(fig, "06-oos-skill", "加入利率没有改善样本外预测", "预测对象：计算机系统设计雇员人数增长，2012–2026 逐月扩展窗口，n = 167–176。数据为最新修订版，考虑发布滞后。来源：BLS、Fed、Moody's，经 FRED。")

    br = pd.read_csv(OUT / "break_frozen_model.csv"); q = br[(br.trained_from == 2003) & (br.trained_to == "2022-11")].sort_values("gap_in_sd")
    nm = {"CES6054150001": "计算机系统设计", "USINFO": "信息业", "CES5051800001": "数据处理与托管", "CES6054120001": "会计", "CES6054130001": "建筑与工程服务", "CES6054160001": "管理与技术咨询", "USCONS": "建筑施工", "PAYEMS": "全部非农"}; tech = {"CES6054150001", "USINFO", "CES5051800001"}
    fig, ax = plt.subplots(figsize=(10, 4.8)); ax.barh([nm[k] for k in q.series], q.mean_gap, height=.55, color=[C[0] if k in tech else C[2] for k in q.series])
    for i, (v, sd) in enumerate(zip(q.mean_gap, q.gap_in_sd)): ax.text(v - .1, i, f"{v:.1f}（{sd:.1f} SD）", va="center", ha="right", fontsize=9, color=SUB)
    ax.set_xlim(q.mean_gap.min() - 1.6, .2); ax.grid(axis="x"); ax.grid(axis="y", visible=False); ax.axvline(0, color=SUB, lw=.8); ax.set_xlabel("实际同比减模型预测，百分点")
    ax.barh([0], [0], color=C[0], label="科技相关"); ax.barh([0], [0], color=C[2], label="对照行业"); ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncol=2)
    save(fig, "07-structural-break", "2023-11 之后的就业低于旧关系，但缺口不限于科技行业", "模型：12 个月增速 ~ 前期增速 + 利率变化 + Baa 利差，用 2003 至 2022-11（剔除 2020–21）估计后冻结系数；检验期 2023-11 至 2026-11，n = 37。\nSD 为样本内残差标准差。这是描述性比较，不能识别 AI 的因果影响。来源：BLS、Fed、Moody's，经 FRED。")

    from cohort_model import NEW, OPT
    co = pd.read_csv(OUT / "cohort_summary.csv"); fig, ax = plt.subplots(1, 3, figsize=(12, 4.8)); y = list(NEW)
    ax[0].bar(y, NEW.values(), width=.7, color=C[0]); ax[0].set_title("新入学国际研究生，千人（实际）"); ax[0].set_xticks(y[::3])
    for k, x, t in (("completions index (AY 2024/25 = 100)", ax[1], "毕业人数指数，2024/25 = 100"), ("OPT stock, all fields, thousand", ax[2], "OPT 存量，千人，全部专业")):
        q = co[co.metric == k]; o = q[q.status != "scenario"]; f = pd.concat([o.tail(1), q[q.status == "scenario"]]); pos = {v: i for i, v in enumerate(q.year)}
        x.plot([pos[v] for v in o.year], o.base, color=C[0], marker="o"); x.plot([pos[v] for v in f.year], f.base, color=C[0], ls="--"); x.plot([pos[v] for v in f.year[1:]], f.base[1:], "o", color=C[0], mfc=SURF); x.fill_between([pos[v] for v in f.year], f.low, f.high, color=C[0], alpha=.15, lw=0)
        x.set_xticks(list(pos.values())[::2], [v[2:] for v in list(pos)[::2]]); x.set_title(t); x.set_ylim(0)
    ax[2].plot([0, 1], [sum(OPT[2024]) , sum(OPT[2025])], "D", color=C[2], ms=7, label="Open Doors 实际值"); ax[2].legend(loc="lower left")
    save(fig, "08-supply-cohorts", "国际研究生毕业流量先降，OPT 存量随后下降", "实线由已观察到的入学人数推算，虚线为情景，阴影为 9 种情景与时长假设的范围。含全部专业及博士，不是 CS 求职者人数。来源：IIE Open Doors 2026，作者推算。")

    fc = pd.read_csv(OUT / "forecasts.csv"); g = fc[(fc.variable == "Federal funds rate")]; num = lambda d: pd.to_numeric(d.value, errors="coerce")
    fig, ax = plt.subplots(figsize=(10, 5.2)); xs = [2027, 2028, 2029]
    for sid, c, l, st in (("SEP-20261209", C[0], "FOMC 中位数，2026-12，年末", "-"), ("SEP-20260916", C[0], "FOMC 中位数，2026-09，年末", ":"), ("CBO-63032", C[1], "CBO，2026-12，Q4 均值", "-")):
        q = g[(g.source_id == sid) & g.target_period.isin(["2027", "2028", "2029"])]; ax.plot(xs, num(q), color=c, ls=st, marker="o", label=l)
    q = g[(g.source_id == "RTRS-FACTBOX") & (g.target_period == "2027") & (g.status == "published")]; v = num(q); cnt = v.value_counts()
    for val, n in cnt.items(): ax.plot([2027 + .06 + .035 * i for i in range(n)], [val] * n, "o", color=C[2], ms=6)
    ax.plot([], [], "o", color=C[2], label=f"卖方机构 2027 加降息后的区间中点，n = {len(v)}"); ax.axhline(4.125, color=SUB, lw=1, ls="--"); ax.text(2029.12, 4.14, "当前 4.125", fontsize=9, color=SUB, ha="right")
    ax.set_xticks(xs); ax.set_xlim(2026.85, 2029.15); ax.set_ylim(3, 5.2); ax.set_ylabel("%"); ax.legend(loc="lower left")
    save(fig, "09-policy-rate-forecasts", "多数预测先加息，到 2028 年才回到当前水平附近", "口径不同：FOMC 为年末中点，CBO 为第四季度平均，卖方为 2027 年所列动作之后的区间中点。卖方 2029 年没有公开数字。\n来源：Federal Reserve、CBO、Reuters 汇总（二手）。截至 2026-12-23。")

    pn = pd.read_csv(OUT / "company_panel.csv"); q = pn[(pn.ticker != "AMZN") & ~pn.deal_year & (pn.fy >= 2010)].dropna(subset=["headcount_growth", "revenue_growth"]); g = q.groupby("fy")[["revenue_growth", "headcount_growth"]].median(); dc = pd.read_csv(OUT / "company_decoupling.csv"); n26 = int((q.fy == 2026).sum())
    fig, ax = plt.subplots(1, 2, figsize=(12, 5.2), gridspec_kw={"width_ratios": [1.25, 1]})
    for k, c, l in (("revenue_growth", C[2], "营收增速"), ("headcount_growth", C[0], "员工数增速")): ax[0].plot(g.index, g[k], color=c, marker="o", ms=5, label=l)
    ax[0].axhline(0, color=SUB, lw=.8); ax[0].legend(ncol=2, loc="upper left"); ax[0].set_ylim(-2, 36); ax[0].set_title("各公司中位数，对数 %"); ax[0].set_xlabel(f"财年截止年份（2026 只有 {n26} 家）")
    for (a, b), c, l in (((2010, 2019), C[2], "2010–19"), ((2023, 2026), C[0], "2023–26")):
        z = q[q.fy.between(a, b)]; ax[1].plot(z.revenue_growth, z.headcount_growth, "o", color=c, ms=6, mec=SURF, mew=.8, label=f"{l}，n = {len(z)}")
        r = dc[(dc["sample"] == "all firms") & (dc.period == ("2010-19" if a == 2010 else "2023-26"))].iloc[0]; xx = np.array([-5, 60]); ax[1].plot(xx, r.intercept + r.slope * xx, color=c)
    ax[1].axhline(0, color=SUB, lw=.8); ax[1].set_xlim(-12, 82); ax[1].set_ylim(-32, 72); ax[1].set_xlabel("营收增速，对数 %"); ax[1].set_ylabel("同年员工数增速，对数 %"); ax[1].legend(loc="upper left"); ax[1].set_title("同样的营收增速，对应的员工增速更低")
    save(fig, "10-revenue-vs-headcount", "2023 年起，大型科技公司营收继续增长，但员工增长明显放慢", "26 家美国上市科技公司，不含 Amazon，剔除主要并购与分拆年份；坐标范围外的个别点未显示。员工数为全球、全部职业。\n来源：SEC XBRL（营收）；StockAnalysis 整理的 10-K 员工数（二手，抽查 4 项一致）。描述性比较，不能识别 AI 的因果影响。")

    ag = pd.read_csv(OUT / "company_aggregate.csv"); ag = ag[ag.group.str.startswith("builders") & ag.fiscal_year.between(2014, 2025)]
    fig, ax = plt.subplots(2, 1, figsize=(10, 6.8), sharex=True)
    for x, k, t, f in ((ax[0], "capex_bn", "CapEx，十亿美元", "{:.0f}"), (ax[1], "employees", "员工数，千人", "{:.0f}")):
        v = ag[k] / (1000 if k == "employees" else 1); x.bar(ag.fiscal_year, v, width=.65, color=C[0]); x.set_title(t); x.set_ylim(0, v.max() * 1.12)
        for y in (2022, 2025): x.text(y, v[ag.fiscal_year == y].iloc[0], f.format(v[ag.fiscal_year == y].iloc[0]), ha="center", va="bottom", fontsize=9, color=INK)
    ax[1].set_xticks(range(2014, 2026)); ax[1].set_xlabel("财年截止年份")
    a22, a25 = (ag[ag.fiscal_year == y].iloc[0] for y in (2022, 2025))
    save(fig, "11-capex-vs-headcount", f"四家 AI 基建公司：三年间 CapEx 增至 {a25.capex_bn / a22.capex_bn:.1f} 倍，员工数只增加 {100 * (a25.employees / a22.employees - 1):.0f}%", "Microsoft、Alphabet、Meta、Oracle 合计。CapEx 为现金流量表中的固定资产购置，不含融资租赁。员工数包含并购（如 Oracle 收购 Cerner）。\n来源：SEC XBRL；员工数同上图。")

    t = pd.read_csv(OUT / "cost_sensitivity.csv"); b = pd.read_csv(OUT / "cost_scenarios.csv").npv.iloc[0] / 1000
    nm = {"us_salary": "美国起薪：$15.0 万 / $9.4 万", "cn_salary": "国内替代年薪：¥9.1 万 / ¥24.9 万", "living_per_month": "生活费每月：$2,300 / $3,463", "opt_fee_initial": "初次 OPT 收费提案：不承担 / 全部承担 $7 万", "opt_fee_stem": "STEM OPT 收费提案：不承担 / 全部承担 $3 万", "internship_hourly": "实习与 co-op 时薪：$58 / $38", "scholarship": "奖学金：25%（已确认）/ 15%",
          "real_discount 0% / 10%": "实际折现率：0% / 10%", "fx: CNY 10% weaker / stronger": "人民币：贬值 10% / 升值 10%", "health_plan_per_year": "学校医保：豁免 / 全价"}
    t = t[t.item.isin(nm)].iloc[::-1]; fig, ax = plt.subplots(figsize=(11, 5.8)); y = np.arange(len(t))
    ax.barh(y, t.npv_favourable / 1000 - b, left=b, height=.55, color=C[0], label="有利取值"); ax.barh(y, t.npv_unfavourable / 1000 - b, left=b, height=.55, color=C[2], label="不利取值")
    ax.axvline(b, color=INK, lw=1); ax.axvline(0, color=SUB, lw=.8, ls="--"); ax.set_yticks(y, [nm[i] for i in t.item]); ax.grid(axis="x"); ax.grid(axis="y", visible=False); ax.set_xlabel("赴美路径相对国内路径的净现值，千美元（虚线为盈亏平衡，黑线为基准）"); ax.legend(loc="lower right")
    save(fig, "12-cost-sensitivity", "奖学金的影响小于起薪、国内替代收入、生活费和 OPT 收费", "每次只改变一个输入。前提是毕业后随即在美国就业；时间为 2027-09 至 2032-12，2026–27 年不变价，实际折现率 5%。\n基准：奖学金 25%，有暑期实习和 6 个月 co-op。来源：Northeastern、SJSU、NACE、MyCOS、国家统计局等，含作者假设，见 cost_inputs.csv。")

    phase2(p)

def phase2(p):
    t = pd.read_csv(OUT / "transmission_timing.csv"); eps = ["dot-com recovery", "GFC recovery", "COVID recovery"]; nm = {"dot-com recovery": "2003 年低点", "GFC recovery": "2009 年低点", "COVID recovery": "2020 年低点"}
    ks = [k for k in t.series_id.unique() if k in ("FEDFUNDS", "DRTSCILM", "NASDAQCOM", "BAA10YM", "CPROFIT", "TEMPHELPS", "JTS540099JOL", "SWE_POSTINGS")]; ks = sorted(ks, key=lambda k: -t[(t.series_id == k) & t.episode.isin(eps)].lead_months.max())
    fig, ax = plt.subplots(figsize=(10, 5.6)); lab = t.drop_duplicates("series_id").set_index("series_id").indicator
    for i, k in enumerate(ks):
        v = t[(t.series_id == k) & t.episode.isin(eps)].dropna(subset=["lead_months"]); ax.plot([v.lead_months.min(), v.lead_months.max()], [i, i], color=GRID, lw=4, zorder=1)
    for j, e in enumerate(eps):
        v = t[t.episode == e].set_index("series_id").lead_months; ax.plot([v.get(k, np.nan) for k in ks], np.arange(len(ks)) + (j - 1) * .17, "o", color=C[j], ms=9, mec=SURF, label=nm[e])
    ax.axvline(0, color=INK, lw=1); ax.text(.4, -.72, "雇员见底", fontsize=9, color=SUB); ax.set_yticks(range(len(ks)), [lab[k] + ("（首次降息）" if k == "FEDFUNDS" else "") for k in ks]); ax.set_ylim(len(ks) - .4, -1); ax.grid(axis="x"); ax.grid(axis="y", visible=False); ax.set_xlabel("比计算机系统设计雇员见底早多少个月（负值为更晚）"); ax.legend(loc="lower right")
    save(fig, "13-transmission-timing", "金融指标大多先于雇员转向，但提前量每次差别很大", "每个点是一次复苏中的转折日期，月度序列用 3 个月平均。只有三次复苏，是日期对照，不是统计检验。缺点表示当时没有数据或没有转折。\n来源：Fed、Moody's、Nasdaq、BEA、BLS、Indeed，经 FRED。")

    s = pd.read_csv(OUT / "supply_segments.csv"); fig, ax = plt.subplots(1, 3, figsize=(12, 4.8), sharex=True)
    for x, k, ti in zip(ax, ("A 国际 CS 硕士，毕业", "C CS 本科，毕业", "A+B+C 合计"), ("国际 CS 硕士", "CS 本科", "CS 本科与硕士合计")):
        q = s[s.segment == k].reset_index(drop=True); n = int((q.status != "scenario").sum()); b0 = q.base[2]
        x.plot(q.index[:n], 100 * q.base[:n] / b0, color=C[0], marker="o"); x.plot(q.index[n - 1:], 100 * q.base[n - 1:] / b0, color=C[0], ls="--"); x.fill_between(q.index, 100 + q.vs_2024_25_low_pct, 100 + q.vs_2024_25_high_pct, color=C[0], alpha=.15, lw=0)
        i6 = q.index[q.year == "2028/29"][0]; r = q.loc[i6]; x.annotate(f"2028/29：{r.vs_2024_25_base_pct:+.0f}%\n（{r.vs_2024_25_low_pct:+.0f}% 至 {r.vs_2024_25_high_pct:+.0f}%）", (i6, 100 * r.base / b0), xytext=(i6 - .2, 16), ha="center", fontsize=10); x.set_title(ti); x.set_ylim(0, 120); x.set_xticks(range(0, 8), [y[2:] for y in q.year], fontsize=9)
    ax[0].set_ylabel("毕业人数，2024/25 学年 = 100")
    save(fig, "14-supply-segments", "国际 CS 硕士可能减半，但全部 CS 毕业生只少约两成", "实线由已观察到的在读与新生人数推算，虚线为情景，阴影为 27 组假设的范围。假设其他 CS 硕士人数不变。毕业人数不等于求职者人数。\n来源：NSF 26-308、NSB 2026、IIE Open Doors 2026、National Student Clearinghouse，作者推算。")

    g = pd.read_csv(OUT / "eligibility.csv"); g = g[g.in_2027_cycle & g.target_role & (g.degree == "Pass") & (g.level == "Intern") & (g.grad_S1 != "Unknown")]
    fig, ax = plt.subplots(figsize=(10, 3.9)); lb = ["May 2029 毕业\n2028 夏季实习", "Dec 2029 毕业\n2028 夏季实习", "Dec 2029 毕业\n2029 夏季实习"]
    for j, (u, l) in enumerate((("post", "岗位"), ("co", "公司"))):
        v = [len(g[g["grad_" + k] == "Pass"]) if u == "post" else g[g["grad_" + k] == "Pass"].company.nunique() for k in ("S1", "S2", "S2next")]; tot = len(g) if u == "post" else g.company.nunique(); y = np.arange(3) + (j - .5) * .36
        ax.barh(y, v, height=.32, color=C[j], label=f"{l}（共 {tot}）")
        for a, w in zip(y, v): ax.text(w + .6, a, str(w), va="center", fontsize=10)
    ax.set_yticks(range(3), lb); ax.invert_yaxis(); ax.grid(axis="x"); ax.grid(axis="y", visible=False); ax.set_xlabel("毕业时间符合要求的数量"); ax.set_xlim(0, 60); ax.legend(loc="lower right")
    save(fig, "15-graduation-gate", "毕业时间规则：May 2029 对 2028 实习最友好，Dec 2029 更适合 2029 实习", "样本：2027 周期、目标角色、接受硕士，且写明毕业时间的实习岗位，日期按周期平移。只看毕业时间，不含工作许可，因此不等于可以投递成功。\n来源：企业招聘页，截至 2026-12-23，便利样本。")

    q = pd.read_csv(OUT / "sector_roles_by_sector.csv").sort_values("early_pct"); q = q[q.postings >= 100]; zh = {"AI application": "AI 应用公司", "AI infrastructure": "AI 基础设施", "AI model labs": "AI 模型公司", "Autonomy robotics defense": "自动驾驶、机器人、国防", "Consumer and fintech platforms": "消费与金融科技平台", "Data and developer platforms": "数据与开发者平台", "Enterprise SaaS": "企业 SaaS"}
    fig, ax = plt.subplots(figsize=(10, 4.6)); y = np.arange(len(q)); ax.barh(y, q.early_pct, height=.55, color=C[0])
    for a, r in zip(y, q.itertuples()): ax.text(r.early_pct + .12, a, f"{r.early_pct:.1f}%  （{r.intern + r.new_grad:.0f} / {r.postings:.0f} 个，{r.early_companies:.0f} / {r.companies:.0f} 家公司）", va="center", fontsize=9, color=SUB)
    ax.set_yticks(y, [zh[k] for k in q.sector]); ax.set_xlim(0, 13.5); ax.grid(axis="x"); ax.grid(axis="y", visible=False); ax.set_xlabel("实习与 New Grad 占该行业在招工程岗位的比例，%")
    save(fig, "16-sector-entry-share", "AI 公司在招岗位多，但很少写给实习生和应届生", "2026-12-23 一天的快照，92 家公司美国工程岗位，按标题去重。12 月多数实习岗位已关闭，比例低于招聘旺季。不含 Google、Microsoft、Amazon、Meta、Apple、NVIDIA。\n来源：企业官方招聘接口。")

    d = pd.read_csv(OUT / "listing_timing.csv"); d = d[(d.kind == "intern") & (d.group == "全部")]; fig, ax = plt.subplots(figsize=(10, 4.4)); xs = [0, 1, 2, 3, 4]
    for r, c, ls in zip(d.itertuples(), (C[0], C[1], C[2], INK), ("-", "-", "-", "--")): ax.plot(xs, [0, r.by_1, r.by_2, r.by_3, r.by_4] if hasattr(r, "by_1") else [0] + [getattr(r, f"_{i}") for i in range(6, 10)], color=c, ls=ls, marker="o", ms=5, label=str(r.year))
    ax.axhline(50, color=SUB, lw=.8, ls=":"); ax.set_xticks(xs, ["8 月 1 日", "9 月 1 日", "10 月 1 日", "11 月 1 日", "12 月 1 日"]); ax.set_ylim(0, 100); ax.set_ylabel("已发布的累计比例，%"); ax.legend(ncol=4, loc="upper left")
    save(fig, "17-intern-listing-timing", "四年来软件实习的发布节奏几乎不变：约一半在 10 月 1 日前出现", "分母为当年 8 月 1 日至 12 月 23 日发布的软件类实习条目，8 月前发布的不在内。n = 1,208、1,326、4,088、4,985。\n收录方式在 2025 年改变，因此只比较年内节奏，不比较数量。来源：SimplifyJobs 公开列表。")

if __name__ == "__main__": main()
