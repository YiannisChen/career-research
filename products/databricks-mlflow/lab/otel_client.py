"""Send a span with the plain OpenTelemetry SDK. The app does not import mlflow at all."""
import os
import urllib.parse
import urllib.request
import json

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor

URI = os.environ.get("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
query = urllib.parse.urlencode({"experiment_name": "permission-agent-lab"})
with urllib.request.urlopen(f"{URI}/api/2.0/mlflow/experiments/get-by-name?{query}") as r:
    experiment_id = json.load(r)["experiment"]["experiment_id"]

provider = TracerProvider(resource=Resource.create({"service.name": "legacy-billing"}))
provider.add_span_processor(SimpleSpanProcessor(OTLPSpanExporter(
    endpoint=f"{URI}/v1/traces", headers={"x-mlflow-experiment-id": experiment_id})))

with provider.get_tracer("lab").start_as_current_span("otel_refund") as span:
    span.set_attribute("refund.amount", 30)
    print("sent trace", format(span.get_span_context().trace_id, "032x"))
provider.shutdown()
