"""Check product metadata and keep the generated resource tables in sync (offline).

usage: python3 tools/check_products.py [--write]
"""
import csv, re, sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PRODUCT = "type id slug name company_id company category editions summary capabilities related_jobs target_level labs resources official_url demo_url screenshots checked".split()
LAB = "type id product_id title level hours cost account_required experience runs platforms verified_platforms verified_on steps".split()
RESOURCE = "id order type edition title url teaches why access minutes verification checked".split()
ENUMS = {
    "type": set("product demo docs architecture blog paper video lab source trial".split()),
    "edition": {"oss", "managed", "both"},
    "access": {"open", "free-account", "paid"},
    "verification": {"hands-on", "read", "title-only", "link-only", "unverified"},
}
EXPERIENCE = {"product": "真实产品", "walkthrough": "导览", "concept": "概念实验"}
PROGRESS = {"demo", "trial", "lab"}  # resource types a learner can complete; they need a stable id
ACCESS = {"free-account": "需免费账号", "paid": "付费"}
KIND = {"product": "产品页", "demo": "演示", "docs": "文档", "architecture": "架构", "blog": "博客", "paper": "论文", "video": "视频", "lab": "Lab", "source": "源码", "trial": "试用"}
LEVELS = {"L1", "L2", "L3", "L4"}
CAPABILITIES = set("tracing evaluation observability reliability data-modeling distributed-systems authorization performance agent-runtime retrieval".split())
TABLE = re.compile(r"(<!-- resources:begin -->\n).*?(<!-- resources:end -->)", re.S)


def front_matter(path):
    m = re.match(r"---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
    return yaml.safe_load(m.group(1)) if m else {}


def table(resources):
    rows = ["| # | 资源 | 类型 | 学什么 | 为什么看 | 分钟 | 备注 |", "|---|---|---|---|---|---|---|"]
    for r in sorted(resources, key=lambda r: r["order"]):
        notes = [ACCESS.get(r["access"]), EXPERIENCE.get(r.get("experience")), None if r["verification"] in {"hands-on", "read"} else "内容还没看"]
        rows.append(f"| {r['order']} | [{r['title']}]({r['url']}) | {KIND[r['type']]} | {r['teaches']} | {r['why']} "
                    f"| {r['minutes'] or '—'} | {'，'.join(n for n in notes if n) or '—'} |")
    return "\n".join(rows) + "\n"


def main():
    write, errors, ids = "--write" in sys.argv, [], []
    jobs = set()
    for f in ("jobs-intern.csv", "jobs-new-grad.csv", "jobs-experienced-sample.csv"):
        with open(ROOT / "data" / f, newline="", encoding="utf-8") as h:
            jobs |= {r["job_id"] for r in csv.DictReader(h)}

    products = sorted(p.parent for p in (ROOT / "products").glob("*/README.md") if p.parent.name != "_template")
    for d in products:
        page, meta = d / "README.md", front_matter(d / "README.md")
        missing = [k for k in PRODUCT if k not in meta]
        if missing:
            errors.append(f"{d.name}: product fields missing {missing}")
            continue
        ids.append(meta["id"])
        if meta["slug"] != d.name:
            errors.append(f"{d.name}: slug {meta['slug']} differs from directory")
        if meta["target_level"] not in LEVELS:
            errors.append(f"{d.name}: bad target_level")
        errors += [f"{d.name}: unknown capability {c}" for c in set(meta["capabilities"]) - CAPABILITIES]
        errors += [f"{d.name}: unknown job id {j}" for j in set(meta["related_jobs"]) - jobs]

        for name in meta["labs"]:
            lab = front_matter(d / name) if (d / name).exists() else {}
            missing = [k for k in LAB if k not in lab]
            if missing:
                errors.append(f"{d.name}/{name}: lab fields missing {missing}")
                continue
            ids.append(lab["id"])
            if lab["product_id"] != meta["id"] or lab["level"] not in LEVELS:
                errors.append(f"{d.name}/{name}: bad product_id or level")
            if lab["experience"] not in {"product", "concept"} or not set(lab["verified_platforms"]) <= set(lab["platforms"]):
                errors.append(f"{d.name}/{name}: bad experience or verified_platforms")

        resources = yaml.safe_load((d / meta["resources"]).read_text(encoding="utf-8"))
        bad = [r.get("title") for r in resources if any(k not in r for k in RESOURCE)]
        if bad:
            errors.append(f"{d.name}: resource fields missing in {bad}")
            continue
        invalid = [f"{d.name}: bad {k} '{r[k]}' in {r['title']}" for r in resources for k, ok in ENUMS.items() if r[k] not in ok]
        invalid += [f"{d.name}: bad minutes in {r['title']}" for r in resources
                    if r["minutes"] is not None and not (type(r["minutes"]) is int and r["minutes"] > 0)]
        labs = {name: front_matter(d / name) for name in meta["labs"] if (d / name).exists()}
        for r in resources:
            if r["type"] not in PROGRESS:
                ids.append(r["id"])
                continue
            if r.get("experience") not in EXPERIENCE or not r.get("id"):
                invalid.append(f"{d.name}: {r['title']} needs id and experience")
                continue
            if r["type"] == "lab":
                lab = labs.get(r["url"], {})
                if (r["id"], r["experience"]) != (lab.get("id"), lab.get("experience")):
                    invalid.append(f"{d.name}: {r['title']} id/experience differ from {r['url']}")
            else:
                ids.append(r["id"])
        if invalid:
            errors += invalid
            continue
        if len({r["order"] for r in resources}) != len(resources):
            errors.append(f"{d.name}: duplicate resource order")

        text = page.read_text(encoding="utf-8")
        body = text.split("\n---\n", 1)[-1]
        if "\n## 快速体验\n" not in body:
            errors.append(f"{d.name}: missing 快速体验 section")
        errors += [f"{d.name}: {meta[k]} not linked in the page" for k in ("official_url", "demo_url") if meta[k] and meta[k] not in body]
        for s in meta["screenshots"]:
            # own screenshot: file under the product directory; vendor screenshot: remote url plus its source page
            ref = s.get("file") or s.get("url")
            if not ref or ref not in body or ("file" in s and not (d / ref).is_file()) or ("url" in s and not s.get("source")):
                errors.append(f"{d.name}: screenshot {ref} missing, not shown or without source")
        new = TABLE.sub(lambda m: m.group(1) + table(resources) + m.group(2), text)
        if not TABLE.search(text):
            errors.append(f"{d.name}: resource table markers missing")
        elif new != text:
            if write:
                page.write_text(new, encoding="utf-8")
            else:
                errors.append(f"{d.name}: resource table out of date, run tools/check_products.py --write")

    errors += [f"duplicate id {i}" for i in {i for i in ids if ids.count(i) > 1}]
    print("\n".join(errors) or f"ok: {len(products)} product(s), {len(ids)} ids")
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
