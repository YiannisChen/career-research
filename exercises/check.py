#!/usr/bin/env python3
"""Run one validation task against your own solution.

    python3 exercises/check.py V02

The first run copies the starter file to exercises/workspace/V02/solution.py (not committed).
Edit that file, run again. When every test passes, paste the printed PASS line into the task page.
Looking at reference.py means the attempt no longer counts as independent.
"""
import datetime, hashlib, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(folder):
    """(passed, total, output) of test_task.py with solution.py in `folder`."""
    try:
        r = subprocess.run([sys.executable, "-m", "unittest", "test_task"], cwd=folder, capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return 0, 0, "tests did not finish within 60 s: a loop that never ends, a deadlock, or a much too slow algorithm"
    ran = re.search(r"Ran (\d+) test", r.stderr)
    total = int(ran.group(1)) if ran else 0
    bad = sum(int(n) for n in re.findall(r"(?:failures|errors)=(\d+)", r.stderr))
    return (max(total - bad, 0) if r.returncode else total), total, r.stderr


def main():
    if len(sys.argv) != 2 or not (HERE / sys.argv[1].upper() / "test_task.py").exists():
        known = ", ".join(sorted(p.parent.name for p in HERE.glob("V*/test_task.py")))
        sys.exit(f"usage: python3 exercises/check.py <task>   tasks: {known}")
    task = sys.argv[1].upper()
    work = HERE / "workspace" / task
    if not (work / "solution.py").exists():
        work.mkdir(parents=True, exist_ok=True)
        shutil.copy(HERE / task / "starter.py", work / "solution.py")
        print(f"created {work / 'solution.py'}\nedit it, then run this command again")
        return
    shutil.copy(HERE / task / "test_task.py", work / "test_task.py")
    passed, total, output = run(work)
    if total and passed == total:
        digest = hashlib.sha256((work / "solution.py").read_bytes()).hexdigest()[:8]
        print(f"PASS {task} {datetime.date.today().isoformat()} tests={passed}/{total} solution={digest}")
    else:
        print(output)
        print(f"not yet: {passed}/{total} tests pass")
        sys.exit(1)


if __name__ == "__main__":
    main()
