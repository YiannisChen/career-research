"""Every code task must be solvable (reference passes) and not already solved (starter fails)."""
import importlib.util, shutil, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check", ROOT / "exercises/check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

errors, n = [], 0
for task in sorted((ROOT / "exercises").glob("V*")):
    n += 1
    for name, should_pass in (("reference.py", True), ("starter.py", False)):
        with tempfile.TemporaryDirectory() as folder:
            shutil.copy(task / name, Path(folder) / "solution.py")
            shutil.copy(task / "test_task.py", folder)
            passed, total, output = check.run(folder)
            if should_pass and (not total or passed != total):
                errors.append(f"{task.name}: reference.py passes {passed}/{total}\n{output[-600:]}")
            if not should_pass and total and passed == total:
                errors.append(f"{task.name}: starter.py already passes every test")
print("\n".join(errors) or f"ok: {n} code tasks")
sys.exit(bool(errors))
