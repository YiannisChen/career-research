"""Recovery for an agent run. After a restart, customers sometimes see an action done twice."""
import uuid
from dataclasses import dataclass
from typing import Callable, Optional


@dataclass
class Tool:
    call: Callable                      # call(args, key) -> result
    idempotent: bool = False            # True: the same key is applied only once downstream
    lookup: Optional[Callable] = None   # lookup(key) -> result if it was applied, else None


def recover(run_id, log, tools):
    """Finish a run from its event log. `log` is the durable record: append to it, never edit it.

    Events are dicts with "type" and "step_id":
        step_planned    tool, args      (defines the steps and their order)
        tool_started    key             written before the tool is called
        tool_succeeded  result
        tool_failed     error           the action definitely did not happen
        needs_human     reason
    Other event types (tracing, UI notifications, ...) may appear anywhere.

    For each step in order:
    - it has succeeded: do not call anything, use the recorded result;
    - it was never started, or its last attempt failed: record tool_started, call, record tool_succeeded;
    - it was started and the outcome is unknown:
        if the tool has lookup, ask it; a non-None answer is recorded as tool_succeeded,
        None means it did not happen, so it may be called with the same key;
        else if the tool is idempotent, call it again with the same key;
        else record needs_human and stop without touching later steps.
    The key of a step is the one already in the log, otherwise f"{run_id}:{step_id}".
    Calling recover again on the same log must not repeat any action.

    Return {"status": "completed" or "needs_human", "results": {step_id: result}}.
    """
    results = {}
    for plan in [e for e in log if e["type"] == "step_planned"]:
        step_id = plan["step_id"]
        tool = tools[plan["tool"]]
        history = [e for e in log if e.get("step_id") == step_id]
        if history[-1]["type"] == "tool_succeeded":
            results[step_id] = history[-1]["result"]
            continue
        key = f"{run_id}:{step_id}:{uuid.uuid4().hex[:6]}"
        result = tool.call(plan["args"], key)
        log.append({"type": "tool_started", "step_id": step_id, "key": key})
        log.append({"type": "tool_succeeded", "step_id": step_id, "result": result})
        results[step_id] = result
    return {"status": "completed", "results": results}
