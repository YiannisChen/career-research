"""Access-request agent on Microsoft Agent Framework with a scripted model (no network, no key)."""
import os
import sqlite3
import tempfile

from agent_framework import (Agent, BaseChatClient, ChatResponse, Content, FunctionInvocationContext,
                             FunctionInvocationLayer, Message, tool)

LAB_DIR = os.environ.get("LAB_DIR", os.path.join(tempfile.gettempdir(), "foundry-lab"))
os.makedirs(LAB_DIR, exist_ok=True)


def db():
    """The "downstream system": the rows that actually change when a tool runs."""
    con = sqlite3.connect(os.path.join(LAB_DIR, "ledger.db"), isolation_level=None)
    con.execute("CREATE TABLE IF NOT EXISTS grants(user TEXT, role TEXT, idem_key TEXT UNIQUE)")
    return con


def rows():
    return [r[:2] for r in db().execute("SELECT * FROM grants")]


class ScriptedClient(FunctionInvocationLayer, BaseChatClient):
    """Stands in for the model. It plays a fixed script based on the tool results seen so far."""

    def __init__(self, script):
        super().__init__()
        self.script = script  # list of (tool_name, arguments)
        self.model_calls = 0

    def _inner_get_response(self, *, messages, stream, options, **kwargs):
        async def respond():
            self.model_calls += 1
            results = [c for m in messages for c in m.contents if c.type == "function_result"]
            if len(results) < len(self.script) and options.get("tool_choice") != "none":
                name, args = self.script[len(results)]
                content = Content.from_function_call(call_id=f"call-{len(results) + 1}", name=name, arguments=args)
            else:
                content = Content.from_text(f"最后一个工具结果：{results[-1].result if results else '无'}")
            return ChatResponse(messages=[Message("assistant", [content])])
        return respond()


@tool(approval_mode="never_require")
def lookup_policy(role: str) -> str:
    """Read-only: who may receive this role."""
    return f"{role}: 需要经理批准"


@tool(approval_mode="always_require")
def grant_access(user: str, role: str) -> str:
    """Write: give a user a role."""
    db().execute("INSERT INTO grants VALUES (?, ?, NULL)", (user, role))
    if os.environ.get("CRASH_AFTER_WRITE"):
        os._exit(17)  # the row is committed, but nobody gets to record the result
    return "granted"


@tool(name="grant_access", approval_mode="always_require")
def grant_access_once(user: str, role: str, ctx: FunctionInvocationContext) -> str:
    """Write: give a user a role, at most once per session."""
    key = f"{ctx.session.session_id}:{user}:{role}"  # built by code, never by the model
    cur = db().execute("INSERT OR IGNORE INTO grants VALUES (?, ?, ?)", (user, role, key))
    if os.environ.get("CRASH_AFTER_WRITE"):
        os._exit(17)
    return "granted" if cur.rowcount else "already granted (no new write)"


SCRIPT = [("lookup_policy", {"role": "db-admin"}), ("grant_access", {"user": "alice", "role": "db-admin"})]


def build(write_tool=grant_access, script=SCRIPT):
    client = ScriptedClient(script)
    return Agent(client=client, name="access-agent", tools=[lookup_policy, write_tool]), client
