"""Offline checks for the documentation. Run from anywhere: python3 tools/check_docs.py

1. every relative link in every Markdown file resolves
2. every JOB- id used in README.md, CAREER-THESIS.md and docs/ exists in data/jobs-*.csv
3. headline figures in README.md, CAREER-THESIS.md and docs/ still match the data tables
4. the two files frozen before the results were known are unchanged
"""
import csv, hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FROZEN = {
    "research/career-strategy/2026-12-24-us-masters-decision-journal.md": "a63919296a4ef23baeb674c6f09590d233a238208a7627381dbbc4023b588320",
    "research/market-trends/cycle-intelligence-benchmark.md": "facb1413c27d89c802b48360529f711da9c821d6d1ece453d914ad594ba1b3ab",
}


SNAPSHOT = "2026-12-24"  # the figures in docs/ describe the data as of this date


def table(name):
    with open(ROOT / "data" / name, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    # postings added after the snapshot are tracked on the website but are not part of the analysis
    return [r for r in rows if (r.get("accessed") or "") <= SNAPSHOT] if name.startswith("jobs-") else rows


def broken_links():
    for p in sorted(ROOT.rglob("*.md")):
        if {".git", ".venv", "raw", "node_modules", "dist", "test-results"} & set(p.parts):
            continue
        for u in re.findall(r"\]\(([^)\s]+)\)", re.sub(r"^```.*?^```|`[^`\n]*`", "", p.read_text(encoding="utf-8"), flags=re.S | re.M)):
            path = u.split("#")[0]
            if path and not re.match(r"[a-z]+:", path) and not (p.parent / path).exists():
                yield f"broken link: {p.relative_to(ROOT)} -> {u}"


def unknown_jobs(pages):
    known = {r["job_id"] for f in ("jobs-intern.csv", "jobs-new-grad.csv", "jobs-experienced-sample.csv") for r in table(f)}
    for name, text in pages.items():
        for j in sorted(set(re.findall(r"JOB-[A-Z]+-H?\d+", text)) - known):
            yield f"unknown job id: {name} {j}"


def expected():
    """(page, text that must appear), computed from the tables."""
    new_grad = table("jobs-new-grad.csv")
    # the 2026-12-24 snapshot; JOB-NG-H* rows were recovered from earlier cycles
    entry = [r for r in new_grad if r["level_check"] == "真实入门级" and not r["job_id"].startswith("JOB-NG-H")]
    ai_title = sum(bool(re.search(r"\b(AI|ML|Machine Learning|Agent)", r["title"])) for r in entry)
    ai_text = sum("LLM / GenAI" in r["skills"] or "Agents / tool use" in r["skills"] for r in entry)
    yield "README.md", f"{len(entry)} 个入门级岗位中，只有 {ai_title} 个标题带 AI、ML 或 Agent，但 {ai_text} 个"
    yield "docs/00-mentor-summary.md", f"{len(entry)} 个入门级岗位中，{ai_title} 个标题带 AI、ML 或 Agent，{ai_text} 个"
    yield "CAREER-THESIS.md", f"{len(entry)} 个入门级岗位中只有 {ai_title} 个标题带 AI、ML 或 Agent，但 {ai_text} 个"
    yield "docs/02-target-roles.md", f"{len(table('jobs-intern.csv'))} 份实习和 {len(new_grad)} 条 New Grad"

    level = {r["item"]: list(r.values())[2:] for r in table("new-grad/level_comparison.csv") if r["kind"] == "capability"}
    skills = "docs/03-skills-capabilities.md"
    a, b, c, _ = level["可靠性与运维"]
    yield skills, f"实习 {a}%，New Grad {b}%，有经验 {c}%"
    yield "docs/00-mentor-summary.md", f"从 {a}% 升到 {b}%"
    a, b, c, _ = level["分布式系统推理"]
    yield skills, f"实习 {a}%，New Grad {b}%，有经验 {c}%"
    yield skills, f"现在 {level['使用并校验 AI 编码工具'][3]}%"

    req = json.loads((ROOT / "data/stats.json").read_text(encoding="utf-8"))["reqsection_core"]
    share = {x[0]: x[2] for x in req["any"]}
    yield skills, (f"Python {share['Python']}%，C++ {share['C++']}%，Java {share['Java']}%，"
                   f"算法 {share['Data structures & algorithms']}%（{req['n']} 份）")


def strategy_figures():
    """knowledge/strategy.yaml is a short version of CAREER-THESIS.md; its numbers must appear there."""
    text = (ROOT / "knowledge/strategy.yaml").read_text(encoding="utf-8")
    thesis = (ROOT / "CAREER-THESIS.md").read_text(encoding="utf-8")
    for n in sorted(set(re.findall(r"\d+(?:\.\d+)?%", text))):
        if n not in thesis:
            yield f"knowledge/strategy.yaml: {n} is not in CAREER-THESIS.md"


def main():
    pages = {str(p.relative_to(ROOT)): p.read_text(encoding="utf-8") for p in [ROOT / "README.md", ROOT / "CAREER-THESIS.md", *sorted((ROOT / "docs").glob("*.md"))]}
    figures = list(expected())
    errors = [*broken_links(), *unknown_jobs(pages)]
    errors += list(strategy_figures())
    errors += [f"figure not found: {page}: {text}" for page, text in figures if text not in pages[page]]
    errors += [f"frozen file changed: {f}" for f, h in FROZEN.items() if hashlib.sha256((ROOT / f).read_bytes()).hexdigest() != h]
    print("\n".join(errors) or f"ok: links, job ids, {len(figures)} figures, {len(FROZEN)} frozen files")
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
