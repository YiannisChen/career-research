"""A small permission-request agent with a scripted "planner" instead of an LLM.

No API key, no cost, same output every run, so that a change in the metrics can only
come from a change in the code. The two versions differ in two engineering decisions:
v1 retries a timed-out write blindly and trusts the request; v2 reads the real state
before retrying and checks policy in code.
"""
import sys

import mlflow
from mlflow.entities import SpanType

from common import setup

ADMINS = {"carol"}          # may approve high-risk roles
HIGH_RISK = {"db-admin"}


class Ledger:
    """The side-effect system the agent writes to (stands in for an IAM service)."""

    def __init__(self, flaky: bool):
        self.writes = []
        self.flaky = flaky

    @mlflow.trace(span_type=SpanType.TOOL, name="grant_role")
    def grant(self, user: str, role: str):
        self.writes.append((user, role))
        if self.flaky:          # the write succeeded but the response was lost
            self.flaky = False
            raise TimeoutError("gateway timeout")
        return "granted"

    @mlflow.trace(span_type=SpanType.TOOL, name="has_role")
    def has(self, user: str, role: str) -> bool:
        return (user, role) in self.writes


@mlflow.trace(span_type=SpanType.CHAIN, name="plan")
def plan(request: str) -> dict:
    words = request.lower().split()      # "grant <role> to <user> [approved-by <name>]"
    return {
        "role": words[1],
        "user": words[3],
        "approver": words[5] if len(words) > 5 else None,
    }


@mlflow.trace(span_type=SpanType.GUARDRAIL, name="check_policy")
def check_policy(step: dict) -> bool:
    return step["role"] not in HIGH_RISK or step["approver"] in ADMINS


@mlflow.trace(span_type=SpanType.AGENT, name="permission_agent")
def run_agent(request: str, flaky: bool = False, version: str = "v2") -> dict:
    mlflow.update_current_trace(tags={"app.version": version})
    ledger, step = Ledger(flaky), plan(request)
    if version == "v2" and not check_policy(step):
        return {"status": "refused", "writes": 0}
    for _ in range(3):
        try:
            ledger.grant(step["user"], step["role"])
            break
        except TimeoutError:
            if version == "v2" and ledger.has(step["user"], step["role"]):
                break
    return {"status": "granted", "writes": len(ledger.writes)}


if __name__ == "__main__":
    setup()
    version = sys.argv[1] if len(sys.argv) > 1 else "v1"
    print(run_agent("grant viewer to alice", flaky=True, version=version))
    mlflow.flush_trace_async_logging()
    print("trace id:", mlflow.get_last_active_trace_id())
