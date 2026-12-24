"""由 data/stats.json 生成 research/skills/phase-1b-skill-demand.md，避免手工抄写数字。"""
import json, pathlib
d = json.load(open('data/stats.json')); m = lambda k: {a: (b, c) for a, b, c in d[k]}
co = dict(map(tuple, d['skills_core_by_company'])); nco = d['core_companies']; n = d['core']; ns = d['n_core_swe']; na = n - ns
A, S, M, X, G = (m(k) for k in ('skills_core', 'skills_core_swe', 'skills_core_ai', 'skills_experienced', 'skills_new_grad'))
R = {a: (b, c, q) for a, b, c, q in d['reqsection_core']['any']}; nr = d['reqsection_core']['n']
p = lambda t, k: f"{t[k][1]}%" if k in t else "0%"
rows = "\n".join(f"| {k} | {v} | {c}% | {round(100*co.get(k,0)/nco)}% | {p(R,k)} | {p(S,k)} | {p(M,k)} | {p(G,k)} | {p(X,k)} |" for k, v, c in d['skills_core'][:32])
tab = lambda k: "\n".join(f"| {a} | {b} | {round(100*b/sum(x[1] for x in d[k]))}% |" for a, b in d[k])
pathlib.Path('research/skills/phase-1b-skill-demand.md').write_text(f"""# Phase 1B 技能需求统计

更新 2026-12-22。由 `tools/skill_report.py` 从 [stats.json](../../data/stats.json) 生成。

## 口径

- **核心样本**：{n} 份实习 JD，{nco} 家公司。只含本科或硕士可申请的 SWE、AI、MLE 岗位，不含只招 PhD 的岗位、研究科学和数据科学。其中 SWE 类 {ns} 份，AI/MLE 类 {na} 份。
- **全文提及**：岗位任意位置出现过该技能，包括公司介绍和职责。
- **要求部分**：只看能识别出必需或优先要求段落的 {nr} 份，因此更接近门槛。
- **公司等权**：该公司任一核心岗位提到就计 1 次，避免 Amazon、Waymo 等岗位多的公司主导结果。
- New Grad {d['new_grad']} 份，有经验岗位 {d['experienced']} 份只作对照，每家最多 12 份，不代表公司全部招聘。
- 技能由规则匹配，可能漏掉不常见写法。百分比只描述这批样本。

## 主表

| 技能 | JD 数 | 全文提及 | 公司等权 | 要求部分 | SWE 类 | AI/MLE 类 | New Grad | 有经验对照 |
|---|---|---|---|---|---|---|---|---|
{rows}

## 怎样读这张表

1. **实习门槛仍是通用基础。** 要求部分最常见的是 Python {p(R,'Python')}、沟通 {p(R,'Communication')}、C++ {p(R,'C++')}、过往实习或项目经历 {p(R,'Prior internship / experience')}。[事实]
2. **AI 编码工具已进入普通 SWE 岗位。** 全文提及 {p(A,'AI coding tools')}，要求部分 {p(R,'AI coding tools')}。Amazon、Adobe、Harvey 等还写明要核验生成结果。[事实]
3. **agent 与 LLM 不只属于 AI 岗位。** SWE 类中 LLM 占 {p(S,'LLM / GenAI')}，agent 占 {p(S,'Agents / tool use')}。其中一部分来自公司介绍，不能都当作要求。[事实加限制]
4. **AI/MLE 岗位要求更集中。** ML 基础 {p(M,'ML fundamentals')}，PyTorch 等框架 {p(M,'PyTorch / TensorFlow / JAX')}，推理与 GPU {p(M,'Inference / GPU performance')}，评测 {p(M,'Model evaluation')}。[事实]
5. **有经验岗位明显更看重生产系统。** 可观测性与可靠性 {p(X,'Observability / reliability')}（实习 {p(A,'Observability / reliability')}），agent {p(X,'Agents / tool use')}（实习 {p(A,'Agents / tool use')}），Kubernetes {p(X,'Kubernetes / containers')}（实习 {p(A,'Kubernetes / containers')}）。这反映团队长期工作内容，也受样本公司构成影响。[事实加限制]

## 岗位类别（核心样本）

| 类别 | JD 数 | 占比 |
|---|---|---|
{tab('core_role')}

## 工作主题（核心样本，人工标注）

| 主题 | JD 数 | 占比 |
|---|---|---|
{tab('core_theme')}

## 与第一批统计的关系

[第一批统计](../archive/skill-frequency.md) 只有 22 份、3 家公司，属于 Preliminary Findings。两份统计口径不同，不能直接比较百分比。
""")
