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
from gate import check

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
THRESHOLDS = {"correct_status": 1.0, "no_duplicate_write": 1.0}


@scorer
def correct_status(outputs, expectations):
    return outputs["status"] == expectations["status"]


@scorer
def no_duplicate_write(outputs, trace):
    """Reads the trace, not the final answer: the answer can look right while the
    system wrote twice."""
    keys = [(s.inputs["user"], s.inputs["role"])
            for s in trace.search_spans(span_type=SpanType.TOOL) if s.name.startswith("grant_role")]
    if outputs["status"] == "granted" and not keys:
        return False    # no record of the write: unknown is not a pass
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
    for name in THRESHOLDS:
        value = result.metrics.get(f"{name}/mean")
        print(f"{version} {name}/mean: {'missing' if value is None else f'{value:.3f}'}")
    if "--gate" in sys.argv:
        problems = check(result.result_df, result.metrics, THRESHOLDS, max(len(ds.to_df()), len(CASES)))
        for p in problems:
            print("  -", p)
        print("GATE FAILED" if problems else "GATE PASSED")
        sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
