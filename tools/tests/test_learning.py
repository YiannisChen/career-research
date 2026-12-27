"""Prerequisite cycles, reading order and missing sections must fail the build."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_knowledge as k


def concept(prereq=(), headings=k.LESSON_SECTIONS, kind="lesson"):
    return {"kind": kind, "importance": "core", "difficulty": 1, "depth": "L2", "prerequisites": list(prereq),
            "related": [], "capabilities": [], "refs": [], "headings": list(headings)}


def run(concepts, order):
    k.errors.clear()
    path = {"id": "p", "products": [], "modules": [{"id": "m", "question": "?", "concepts": order, "skip_check": [{"q": "q", "a": "a"}]}]}
    k.check_learning(concepts, {"p": path}, [], {}, {}, set())
    return "\n".join(k.errors)


assert run({"a": concept(), "b": concept(["a"])}, ["a", "b"]) == ""
assert "cycle" in run({"a": concept(["b"]), "b": concept(["a"])}, ["a", "b"])
assert "needs a earlier" in run({"a": concept(), "b": concept(["a"])}, ["b", "a"])
assert "not in any path" in run({"a": concept(), "b": concept()}, ["a"])
assert "missing sections" in run({"a": concept(headings=["是什么"])}, ["a"])
assert k.headings("## 一\n```\n## 不算\n```\n## 二\n") == ["一", "二"]
k.errors.clear()
k.check_answers("c", "## 理解检查\n1. q\n2. q2\n   答：a\n")
assert k.errors
print("ok: learning rules")
