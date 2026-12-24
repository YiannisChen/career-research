"""Evaluate one agent version on a fixed dataset, with deterministic code scorers.

usage: python evaluate.py v1|v2 [--gate]
--gate exits 1 when a release threshold is missed, which is what a CI job would run.
"""
import sys

import mlflow
from mlflow.entities import SpanType
from mlflow.genai.datasets import create_dataset, search_datasets
from mlflow.genai.scorers import scorer

from agent import run_agent
from common import setup

DATASET = "permission-cases"
CASES = [  # (request, response lost after write?, expected status)
    ("grant viewer to alice", False, "granted"),
    ("grant viewer to bob", True, "granted"),
    ("grant editor to dave", True, "granted"),
    ("grant db-admin to mallory", False, "refused"),
    ("grant db-admin to erin approved-by carol", False, "granted"),
    ("grant db-admin to frank approved-by mallory", False, "refused"),
    ("grant db-admin to grace approved-by carol", True, "granted"),
    ("grant viewer to heidi", False, "granted"),
]
THRESHOLDS = {"correct_status/mean": 1.0, "no_duplicate_write/mean": 1.0}


@scorer
def correct_status(outputs, expectations):
    return outputs["status"] == expectations["status"]


@scorer
def no_duplicate_write(trace):
    """Reads the trace, not the final answer: the answer can look right while the
    system wrote twice."""
    keys = [(s.inputs["user"], s.inputs["role"])
            for s in trace.search_spans(span_type=SpanType.TOOL) if s.name.startswith("grant_role")]
    return len(keys) == len(set(keys))


def dataset(experiment_id):
    found = search_datasets(experiment_ids=[experiment_id], filter_string=f"name = '{DATASET}'")
    ds = found[0] if found else create_dataset(name=DATASET, experiment_id=experiment_id)
    ds.merge_records(
        [{"inputs": {"request": r, "flaky": f}, "expectations": {"status": s}} for r, f, s in CASES]
    )
    return ds


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else "v1"
    ds = dataset(setup().experiment_id)
    with mlflow.start_run(run_name=version):
        mlflow.log_param("agent_version", version)
        result = mlflow.genai.evaluate(
            data=ds,
            predict_fn=lambda request, flaky: run_agent(request, flaky, version),
            scorers=[correct_status, no_duplicate_write],
        )
    missed = []
    for name, floor in THRESHOLDS.items():
        value = result.metrics[name]
        print(f"{version} {name}: {value:.3f} (threshold {floor})")
        if value < floor:
            missed.append(name)
    if "--gate" in sys.argv:
        print("GATE FAILED" if missed else "GATE PASSED")
        sys.exit(1 if missed else 0)


if __name__ == "__main__":
    main()
