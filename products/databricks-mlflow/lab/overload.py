"""What happens to traces when the app produces them faster than they can be exported?

usage: python overload.py <label> [n]
Change the behaviour with environment variables, not code:
  MLFLOW_ASYNC_TRACE_LOGGING_MAX_QUEUE_SIZE, MLFLOW_ASYNC_TRACE_LOGGING_MAX_WORKERS,
  MLFLOW_TRACE_SAMPLING_RATIO, MLFLOW_ENABLE_ASYNC_TRACE_LOGGING
"""
import sys
import time

import mlflow

from common import URI

# A separate experiment, so these throwaway traces do not bury the agent's traces.
mlflow.set_tracking_uri(URI)
experiment = mlflow.set_experiment("permission-agent-lab-overload")
label, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 500
start = time.perf_counter()
for i in range(n):
    with mlflow.start_span(name=label) as span:
        span.set_inputs({"i": i})
app_seconds = time.perf_counter() - start
mlflow.flush_trace_async_logging()
total_seconds = time.perf_counter() - start

stored, token = 0, None
while True:
    page = mlflow.MlflowClient().search_traces(
        locations=[experiment.experiment_id], filter_string=f"trace.name = '{label}'",
        max_results=500, page_token=token, include_spans=False)
    stored, token = stored + len(page), page.token
    if not token:
        break
print(f"{label}: created {n}, stored {stored}, lost {n - stored}; "
      f"app loop {app_seconds:.2f}s, including export {total_seconds:.2f}s")
