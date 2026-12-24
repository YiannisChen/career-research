"""Release gate that fails closed.

result.metrics["<scorer>/mean"] is not enough: MLflow 3.19.0 averages only the rows that got
a score, so a scorer that crashes or returns None/NaN on some cases still reports 1.000.
The gate therefore checks every row and computes the mean over all of them.
"""
import math
import numbers

import numpy as np


def _score(value):
    """A finite bool or number, else None (missing)."""
    if isinstance(value, (bool, np.bool_)):
        return float(value)
    if isinstance(value, numbers.Real) and math.isfinite(value):
        return float(value)
    return None


def check(rows, metrics, thresholds, expected_rows):
    """Return the reasons to block a release; an empty list means pass.

    rows: result.result_df; metrics: result.metrics; thresholds: {scorer name: minimum mean}.
    """
    problems = []
    if expected_rows == 0 or rows is None or len(rows) != expected_rows:
        return [f"expected {expected_rows} scored cases, got {0 if rows is None else len(rows)}"]

    missing_traces = sum(1 for t in rows.get("trace_id", [None] * len(rows)) if not isinstance(t, str) or not t)
    if missing_traces:
        problems.append(f"{missing_traces} case(s) without a trace")

    for name, count in metrics.items():
        if name.endswith("error_count") and count:
            problems.append(f"{name} = {int(count)}")

    for name, floor in thresholds.items():
        column = f"{name}/value"
        if column not in rows:
            problems.append(f"{name}: no scores at all")
            continue
        scores = [_score(v) for v in rows[column]]
        missing = sum(s is None for s in scores)
        if missing:
            problems.append(f"{name}: no usable score for {missing} of {len(scores)} case(s)")
        mean = sum(s for s in scores if s is not None) / len(scores)
        if mean < floor:
            problems.append(f"{name}: {mean:.3f} < {floor} over all {len(scores)} cases")
    return problems
