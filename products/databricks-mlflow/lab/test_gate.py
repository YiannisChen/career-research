"""The gate must block when evidence is missing. Runs real evaluations against a temporary
SQLite store; no server, key or network needed.

usage: python -m unittest test_gate
"""
import math
import os
import tempfile
import unittest

import common  # noqa: F401  sets the telemetry opt-out before mlflow is imported
import mlflow
import pandas as pd
from mlflow.genai.scorers import scorer

from evaluate import no_duplicate_write
from gate import check

CASES = [{"inputs": {"i": i}} for i in range(4)]


def good_app(i):
    return {"status": "granted", "i": i}


def passes(outputs):
    return True


def crashes_on_some(outputs):
    if outputs["i"] > 0:
        raise ValueError("boom")
    return True


def crashes_on_all(outputs):
    raise ValueError("boom")


def none_on_some(outputs):
    return True if outputs["i"] == 0 else None


def nan_on_some(outputs):
    return 1.0 if outputs["i"] == 0 else math.nan


class RealEvaluations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        mlflow.set_tracking_uri(f"sqlite:///{os.path.join(cls.tmp.name, 'test.db')}")
        mlflow.set_experiment("gate-test")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def gate(self, fn, app=good_app, name="s"):
        result = mlflow.genai.evaluate(
            data=CASES, predict_fn=app, scorers=[scorer(name=name)(fn)])
        return result, check(result.result_df, result.metrics, {name: 1.0}, len(CASES))

    def test_complete_scores_pass(self):
        self.assertEqual(self.gate(passes)[1], [])

    def test_partial_scores_are_blocked_although_mean_is_one(self):
        for fn in (crashes_on_some, none_on_some, nan_on_some):
            with self.subTest(fn.__name__):
                result, problems = self.gate(fn)
                self.assertEqual(result.metrics["s/mean"], 1.0)  # what a naive gate reads
                self.assertTrue(problems)

    def test_no_scores_at_all(self):
        self.assertTrue(self.gate(crashes_on_all)[1])

    def test_app_failure_is_blocked(self):
        def app(i):
            if i > 0:
                raise RuntimeError("app down")
            return good_app(i)

        self.assertTrue(self.gate(passes, app=app)[1])

    def test_granted_without_a_write_span_is_not_a_pass(self):
        """If tool spans are not recorded, "no duplicate" must not be vacuously true."""
        result = mlflow.genai.evaluate(
            data=CASES, predict_fn=good_app, scorers=[no_duplicate_write])
        self.assertTrue(check(result.result_df, result.metrics, {"no_duplicate_write": 1.0}, len(CASES)))


class MissingEvidence(unittest.TestCase):
    def test_missing_trace(self):
        rows = pd.DataFrame({"trace_id": ["tr-1", None], "s/value": [True, True]})
        self.assertTrue(check(rows, {}, {"s": 1.0}, 2))

    def test_missing_rows_or_empty_run(self):
        rows = pd.DataFrame({"trace_id": ["tr-1"], "s/value": [True]})
        self.assertTrue(check(rows, {}, {"s": 1.0}, 2))
        self.assertTrue(check(rows.iloc[:0], {}, {"s": 1.0}, 0))
        self.assertTrue(check(None, {}, {"s": 1.0}, 2))

    def test_missing_scorer_column_and_infinity(self):
        rows = pd.DataFrame({"trace_id": ["tr-1"], "s/value": [math.inf]})
        self.assertTrue(check(rows, {}, {"s": 1.0}, 1))
        self.assertTrue(check(rows, {}, {"other": 1.0}, 1))


if __name__ == "__main__":
    unittest.main()
