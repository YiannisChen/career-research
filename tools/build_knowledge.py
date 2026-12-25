"""Validate the knowledge layer, then generate the tables in docs/ and knowledge/index.json (offline).

usage: python3 tools/build_knowledge.py [--write]
"""
import csv, datetime, json, re, sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
MARKS = {"required": "●", "duty": "◐", "bonus": "○"}
errors = []


def load(name):
    return yaml.safe_load((ROOT / "knowledge" / f"{name}.yaml").read_text(encoding="utf-8"))


def front_matter(path):
    m = re.match(r"---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
    return yaml.safe_load(m.group(1))


def rel(path, start="docs"):
    return "../" + path if start == "docs" else path


def index_by(rows, key="id"):
    out = {}
    for r in rows:
        if r[key] in out:
            errors.append(f"duplicate id {r[key]}")
        out[r[key]] = r
    return out


def check(where, refs, known):
    errors.extend(f"{where}: unknown reference {r}" for r in refs if r not in known)


def collect():
    companies = index_by(load("companies"))
    caps = index_by(load("capabilities"))
    skills = index_by(load("skills"))
    problems = index_by(load("problems"))
    roles_file = load("roles")
    roles = index_by(roles_file["roles"], "tier")
    projects = index_by(load("projects"))
    roadmap = load("roadmap")
    progress = load("progress")["entries"] or []

    segments = index_by(load("segments"))
    teams = load("teams")
    comparisons = index_by(load("comparisons"))

    jobs = {}
    for f in ("jobs-intern.csv", "jobs-new-grad.csv", "jobs-experienced-sample.csv"):
        with open(ROOT / "data" / f, newline="", encoding="utf-8") as h:
            for r in csv.DictReader(h):
                if r["job_id"] in jobs:
                    errors.append(f"{f}: duplicate job_id {r['job_id']}")
                if None in r or None in r.values():
                    errors.append(f"{f}: {r['job_id']} has the wrong number of columns")
                elif r["status"] not in {"Open", "Closed", "Unknown"} or not re.match(r"https?://", r["url"]) or not re.match(r"\d{4}-\d\d-\d\d$", r["accessed"]):
                    errors.append(f"{f}: {r['job_id']} needs status Open/Closed/Unknown, a url and an accessed date")
                jobs[r["job_id"]] = {k: r.get(k) for k in ("job_id", "company", "title", "url", "status")}

    products, resources, labs = {}, {}, {}
    for page in sorted((ROOT / "products").glob("*/README.md")):
        d = page.parent
        if d.name == "_template":
            continue
        meta = front_matter(page)
        products[meta["id"]] = {**meta, "page": f"products/{d.name}/README.md"}
        for name in meta["labs"]:
            lab = front_matter(d / name)
            # verified_on / verified_platforms describe the agent's run, never the person's progress (see progress.yaml)
            labs[lab["id"]] = {**lab, "page": f"products/{d.name}/{name}", "verified_by": "agent"}
        for r in yaml.safe_load((d / meta["resources"]).read_text(encoding="utf-8")):
            url = r["url"] if "://" in r["url"] else f"products/{d.name}/{r['url']}"
            rid = r.get("id")
            if not rid:
                errors.append(f"{d.name}: resource without id: {r['title']}")
                continue
            if rid in resources:
                errors.append(f"duplicate id {rid}")
            resources[rid] = {**r, "url": url, "product_id": meta["id"]}
    for r in load("resources") + load("company-resources"):
        missing = {"id", "type", "title", "url", "teaches", "capabilities", "access", "verification", "checked"} - set(r)
        if missing or r["access"] not in {"open", "free-account", "paid"} or r["verification"] not in {"hands-on", "read", "title-only", "link-only", "unverified"}:
            errors.append(f"{r['id']}: bad resource fields {sorted(missing)}")
        if r["id"] in resources:
            errors.append(f"duplicate id {r['id']}")
        resources[r["id"]] = {**r, "product_id": None}

    tags = {t for c in caps.values() for t in c["tags"]}
    milestones = {m["id"]: {**m, "project": p["id"]} for p in projects.values() for m in p["milestones"]}
    for c in caps.values():
        if c["kind"] not in {"fundamental", "judgment", "transferable"} or c["priority"] not in {"P0", "P1", "P2", "P3"}:
            errors.append(f"{c['id']}: bad kind or priority")
    for s in skills.values():
        check(s["id"], s["capabilities"], caps)
    for p in products.values():
        check(p["id"], p["capabilities"], tags)
        check(p["id"], [p["company_id"]], companies)
    for r in resources.values():
        check(r["id"] if r["product_id"] is None else r["product_id"], r.get("capabilities", []), caps)
    for p in problems.values():
        check(p["id"], p["capabilities"], caps)
        check(p["id"], p["products"], products)
        check(p["id"], p["roles"], roles)
        check(p["id"], p["milestones"], milestones)
    check("roles", [r["job_id"] for r in roles.values()] + roles_file["alternates"], jobs)
    check("roles", [r["company_id"] for r in roles.values() if r["company_id"]], companies)
    for s in roles_file["signals"]:
        check(s["name"], [s["capability"]] if "capability" in s else [], caps)
        check(s["name"], [s["skill"]] if "skill" in s else [], skills)
        check(s["name"], s["marks"], roles)
        check(s["name"], s["marks"].values(), MARKS)
    for p in projects.values():
        check(p["id"], p["problems"], problems)
        for m in p["milestones"]:
            check(m["id"], m["capabilities"], caps)
    check("roadmap products", [p["id"] for p in roadmap["products"]], products)
    for m in roadmap["months"]:
        check(m["month"], m["refs"], {**resources, **labs})
        if m["project"]:
            check(m["month"], [m["project"]], milestones)
            if m["project"] in milestones and milestones[m["project"]]["month"] != m["month"]:
                errors.append(f"{m['month']}: milestone {m['project']} belongs to {milestones[m['project']]['month']}")
    slots, slugs = {}, set()
    for s in segments.values():
        check(s["id"], [s["company_id"]], companies)
        for c in s["categories"]:
            slots[(s["company_id"], s["slug"], c["slug"])] = c
            check(c["slug"], c["problems"], problems)
            check(c["slug"], c["capabilities"], caps)
            for p in c["products"]:
                if p["slug"] in slugs:
                    errors.append(f"duplicate product slug {p['slug']}")
                slugs.add(p["slug"])
                if "id" in p:
                    check(p["slug"], [p["id"]], products)
                    if p["id"] in products and products[p["id"]]["slug"] != p["slug"]:
                        errors.append(f"{p['slug']}: slug differs from {p['id']}")
                elif not p.get("official_url"):
                    errors.append(f"{p['slug']}: needs official_url or a product page id")
    placed = []
    for t in teams:
        check(t["name"], t["jobs"], jobs)
        placed += t["jobs"]
        if t["basis"] not in {"named", "team", "pool", "unknown"}:
            errors.append(f"team {t['name']}: bad basis")
        if t["segment"]:
            if not any(k[:2] == (t["company_id"], t["segment"]) and t["category"] in (None, k[2]) for k in slots):
                errors.append(f"team {t['name']}: unknown segment/category")
    for cid in {t["company_id"] for t in teams}:
        name = companies[cid]["name"]
        mine = {j for j, r in jobs.items() if r["company"] == name and not j.startswith("EXP-")}
        check(f"teams of {name} (job without a team)", sorted(mine - set(placed)), {})
    errors.extend(f"job in two teams: {j}" for j in sorted({j for j in placed if placed.count(j) > 1}))
    for r in resources.values():
        if r.get("tier", "intro") not in {"intro", "advanced", "deep"}:
            errors.append(f"{r['id']}: bad tier")
        if r.get("company_id"):
            check(r["id"], [r["company_id"]], companies)
    for c in comparisons.values():
        check(c["id"], [i["product"] for i in c["items"] if "product" in i], products)
        errors.extend(f"{c['id']}: {r['dimension']} needs {len(c['items'])} cells" for r in c["rows"] if len(r["cells"]) != len(c["items"]))

    check("financials", [f["company_id"] for f in load("financials")], companies)

    known = {*resources, *labs, *caps, *(f"{m['project']}/{m['id']}" for m in milestones.values())}
    for e in progress:
        check("progress", [e.get("ref")], known)
        if e.get("status") not in {"in-progress", "passed"} or (e.get("status") == "passed" and not e.get("evidence")):
            errors.append(f"progress {e.get('ref')}: bad status, or passed without evidence")

    return dict(companies=companies, products=products, labs=labs, resources=resources, capabilities=caps,
                skills=skills, problems=problems, roles=roles, projects=projects, roadmap=roadmap,
                progress=progress, signals=roles_file["signals"], segments=segments, teams=teams, comparisons=comparisons,
                jobs={j: jobs[j] for j in sorted({*(r["job_id"] for r in roles.values()), *roles_file["alternates"],
                                                  *(j for p in products.values() for j in p["related_jobs"]),
                                                  *(j for t in teams for j in t["jobs"])}) if j in jobs})


def backlinks(k):
    """Reverse links, so a consumer can browse from any entity without joining."""
    for cid, c in k["companies"].items():
        c["products"] = [p for p, v in k["products"].items() if v["company_id"] == cid]
        c["roles"] = [t for t, r in k["roles"].items() if r["company_id"] == cid]
        c["segments"] = [s["id"] for s in sorted(k["segments"].values(), key=lambda s: s["order"]) if s["company_id"] == cid]
        c["resources"] = [r for r, v in k["resources"].items() if v.get("company_id") == cid]
    for cid, c in k["capabilities"].items():
        c["skills"] = [s for s, v in k["skills"].items() if cid in v["capabilities"]]
        c["problems"] = [p for p, v in k["problems"].items() if cid in v["capabilities"]]
        c["products"] = [p for p, v in k["products"].items() if set(c["tags"]) & set(v["capabilities"])]
        c["roles"] = sorted({t for s in k["signals"] if s.get("capability") == cid for t in s["marks"]})
        c["milestones"] = [m["id"] for p in k["projects"].values() for m in p["milestones"] if cid in m["capabilities"]]
        c["resources"] = [r for r, v in k["resources"].items() if cid in v.get("capabilities", [])]
    for pid, p in k["products"].items():
        p["problems"] = [x for x, v in k["problems"].items() if pid in v["products"]]
        p["resource_ids"] = [r for r, v in k["resources"].items() if v["product_id"] == pid]
        p["lab_ids"] = [x for x, v in k["labs"].items() if v["product_id"] == pid]


def md(header, rows):
    return "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)] +
                     ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]) + "\n"


def tables(k):
    caps, products, labs, resources = k["capabilities"], k["products"], k["labs"], k["resources"]
    kind = {"fundamental": "CS 基础", "judgment": "工程判断", "transferable": "可迁移能力"}
    tiers = list(k["roles"])
    short = lambda pid: f"[{products[pid]['name']}]({rel(products[pid]['page'])})"
    name = lambda c: caps[c]["name"]

    def ref(i):
        if i in labs:
            return f"[{products[labs[i]['product_id']]['name']} Lab]({rel(labs[i]['page'])})"
        r = resources[i]
        return f"[{r['title']}]({r['url'] if '://' in r['url'] else rel(r['url'])})"

    def jd(c, use):
        mine = [t for t in tiers if k["roles"][t]["use"] == use]
        return f"{len(set(mine) & set(c['roles']))}/{len(mine)}"

    order = sorted(caps.values(), key=lambda c: (c["priority"], c["id"]))
    out = {
        "signals": md(["JD 要求"] + [f"{t} {k['roles'][t]['label']}" for t in tiers],
                      [[s["name"]] + [MARKS.get(s["marks"].get(t), "") for t in tiers] for s in k["signals"]]),
        "capabilities": md(["优先级", "能力", "类型", "主投 JD", "标尺 JD", "起点", "2027-06", "可验证的证据", "怎么练"],
                           [[f"**{c['priority']}**", c["name"], kind[c["kind"]], jd(c, "apply"), jd(c, "benchmark"),
                             c["start"], c["target"], c["evidence"], c["practice"]] for c in order]),
        "why": md(["能力", "优先级的理由"], [[c["name"], c["why"]] for c in order]),
        "map": md(["业务需要", "工程问题", "技术壁垒", "能力", "产品", "岗位", "项目"],
                  [[p["business"], p["engineering"], p["barrier"], "、".join(map(name, p["capabilities"])),
                    "、".join(map(short, p["products"])), "、".join(k["roles"][t]["label"] for t in p["roles"]), " ".join(p["milestones"])]
                   for p in k["problems"].values()]),
        "skills": md(["优先级", "技能", "服务于", "起点", "什么时候学"],
                     [[s["priority"], s["name"], "、".join(map(name, s["capabilities"])), s["start"], s["when"]]
                      for s in sorted(k["skills"].values(), key=lambda s: (s["priority"], s["id"]))]),
        "milestones": md(["时间", "里程碑", "完成标准", "对应能力"],
                         [[m["month"], f"**{m['id']} {m['name']}**", m["done"], "、".join(map(name, m["capabilities"]))]
                          for p in k["projects"].values() for m in p["milestones"]]),
        "months": md(["时间", "编码与英文", "后端与分布式", "Agent、评测、权限", "项目", "开源", "月底过关"],
                     [[m["label"], m["coding"], m["systems"], m["agentic"], m["project"] or "—", m["opensource"] or "—",
                       "；".join(m["gate"])] for m in k["roadmap"]["months"]]),
        "reading": md(["时间", "资源与 Lab（按顺序）"],
                      [[m["label"], "、".join(map(ref, m["refs"]))] for m in k["roadmap"]["months"] if m["refs"]]),
        "tiers": md(["产品", "取舍", "目标深度", "安排", "理由", "Lab 类型", "Lab 已验证系统"],
                    [[short(p["id"]), {"core": "**必修**", "elective": "选修"}[p["tier"]], p["depth"], p["month"] or "按需", p["why"],
                      "、".join(sorted({"真实产品" if labs[x]["experience"] == "product" else "概念实验" for x in products[p["id"]]["lab_ids"]})),
                      "、".join(sorted({s for x in products[p["id"]]["lab_ids"] for s in labs[x]["verified_platforms"]}))]
                     for p in k["roadmap"]["products"]]),
        "verification": md(["级别", "怎样算过"], [[a, b] for a, b in k["roadmap"]["verification"].items()]),
    }
    return out


def main():
    write = "--write" in sys.argv
    k = collect()
    if errors:
        print("\n".join(errors))
        return 1
    backlinks(k)
    generated = tables(k)
    used, stale = set(), []
    for page in sorted((ROOT / "docs").glob("*.md")):
        text = page.read_text(encoding="utf-8")

        def fill(m):
            used.add(m.group(2))
            return m.group(1) + generated[m.group(2)] + m.group(3)

        new = re.sub(r"(<!-- knowledge:(\w+) -->\n).*?(<!-- /knowledge -->)", fill, text, flags=re.S)
        if new != text:
            stale.append(page)
            if write:
                page.write_text(new, encoding="utf-8")
    index = json.dumps(k, ensure_ascii=False, indent=1, default=lambda d: d.isoformat() if isinstance(d, datetime.date) else str(d)) + "\n"
    target = ROOT / "knowledge/index.json"
    if not target.exists() or target.read_text(encoding="utf-8") != index:
        stale.append(target)
        if write:
            target.write_text(index, encoding="utf-8")
    errors.extend(f"table not used by any page: {n}" for n in set(generated) - used)
    if stale and not write:
        errors.extend(f"out of date: {p.relative_to(ROOT)} (run tools/build_knowledge.py --write)" for p in stale)
    print("\n".join(errors) or "ok: " + ", ".join(f"{len(k[n])} {n}" for n in ("companies", "products", "labs", "resources", "capabilities", "skills", "problems", "roles", "projects", "segments", "teams", "comparisons")))
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
