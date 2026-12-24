"""The server dies while the app is running. Does the business call still succeed?

usage: python outage.py   (start it with the server up, stop the server when asked)
"""
import time

import mlflow

from agent import run_agent
from common import setup

setup()
input("Stop the MLflow server now, then press Enter ")
start = time.perf_counter()
print(run_agent("grant viewer to alice"))
print(f"business call returned after {time.perf_counter() - start:.2f}s")
mlflow.flush_trace_async_logging()
print(f"trace flush returned after {time.perf_counter() - start:.2f}s")
print("trace id:", mlflow.get_last_active_trace_id())
