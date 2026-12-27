"""Run every ```python block in the concept pages and render every mermaid diagram.

usage: python3 tools/check_concept_code.py [slug ...]
Blocks must use only the standard library , no network,
and finish quickly. Mark a block that cannot run here as ```python no-run.
"""
import re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MERMAID = """
import { renderMermaidSVG } from 'beautiful-mermaid';
import fs from 'node:fs';
let bad = 0;
for (const [name, source] of JSON.parse(fs.readFileSync(0, 'utf8'))) {
  try { renderMermaidSVG(source); } catch (e) { console.log(`${name}: mermaid: ${e.message}`); bad = 1; }
}
process.exit(bad);
"""


def main():
    pages = sorted((ROOT / "knowledge/concepts").glob("*.md"))
    wanted = set(sys.argv[1:])
    failed, diagrams, count = [], [], 0
    for page in pages:
        if page.name == "README.md" or (wanted and page.stem not in wanted):
            continue
        text = page.read_text(encoding="utf-8")
        for i, code in enumerate(re.findall(r"^```python[ \t]*\n(.*?)^```", text, re.S | re.M), 1):
            count += 1
            with tempfile.TemporaryDirectory() as folder:
                try:
                    r = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=20, cwd=folder)
                except subprocess.TimeoutExpired:
                    failed.append(f"{page.stem} block {i}: timed out")
                    continue
            if r.returncode:
                failed.append(f"{page.stem} block {i}: {r.stderr.strip().splitlines()[-1]}")
        diagrams += [(page.stem, d) for d in re.findall(r"^```mermaid[ \t]*\n(.*?)^```", text, re.S | re.M)]
    app = ROOT / "website/app"
    if diagrams and (app / "node_modules/beautiful-mermaid").exists():
        import json
        r = subprocess.run(["node", "--input-type=module", "-e", MERMAID], input=json.dumps(diagrams), capture_output=True, text=True, cwd=app)
        if r.returncode:
            failed.append(r.stdout.strip() or r.stderr.strip()[-500:])
    print("\n".join(failed) or f"ok: {count} python blocks, {len(diagrams)} diagrams")
    return bool(failed)


if __name__ == "__main__":
    sys.exit(main())
