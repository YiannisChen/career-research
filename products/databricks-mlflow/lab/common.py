"""Shared settings: every script talks to the local server, nothing leaves the machine."""
import os

os.environ.setdefault("MLFLOW_DISABLE_TELEMETRY", "true")
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "true")

import mlflow

URI = os.environ.get("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
EXPERIMENT = "permission-agent-lab"


def setup():
    mlflow.set_tracking_uri(URI)
    return mlflow.set_experiment(EXPERIMENT)
