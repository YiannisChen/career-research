"""V16: an agent loop driven by an injected model."""
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Tool:
    fn: Callable                       # called as fn(**args)
    params: dict = field(default_factory=dict)  # name -> type; all required, no others allowed
    writes: bool = False               # True: has side effects, needs approval


def run_agent(model, tools, task, approve, max_steps=5):
    """Run the loop and return {"status": ..., "answer": ..., "messages": [...]}.

    model(messages) returns one of
        {"type": "final", "content": str}
        {"type": "tool_call", "name": str, "args": dict}
    It is called at most max_steps times.

    messages starts with {"role": "user", "content": task}. Each tool call adds
        {"role": "assistant", "name": name, "args": args}
        {"role": "tool", "name": name, "ok": bool, "content": ...}
    When ok is True, content is the tool's return value; otherwise a str explaining what
    went wrong, so the model can react: unknown tool, missing / extra / wrongly typed
    argument (type must match exactly, e.g. True is not an int), the tool raising, or
    approval refused. A bad call never runs the tool.

    approve(name, args) is asked once per valid call to a tool with writes=True, and never
    for other calls. The tool runs only if it returns True.

    status "done": answer is the model's final content.
    status "max_steps": answer is None.
    """
    raise NotImplementedError
