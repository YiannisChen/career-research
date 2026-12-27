import unittest

from solution import Tool, recover


def planned(step_id, tool, **args):
    return {"type": "step_planned", "step_id": step_id, "tool": tool, "args": args}


def started(step_id, key=None):
    return {"type": "tool_started", "step_id": step_id, "key": key or f"run1:{step_id}"}


def succeeded(step_id, result):
    return {"type": "tool_succeeded", "step_id": step_id, "result": result}


class World:
    """A downstream system. It applies each call, deduplicating by key only if `dedupe`."""

    def __init__(self, log, dedupe=True):
        self.log, self.dedupe = log, dedupe
        self.applied, self.calls, self.by_key = [], [], {}
        self.started_before_call = []

    def call(self, args, key):
        self.calls.append(key)
        self.started_before_call.append(any(e["type"] == "tool_started" and e["key"] == key for e in self.log))
        if self.dedupe and key in self.by_key:
            return self.by_key[key]
        self.applied.append(args)
        self.by_key[key] = f"done-{len(self.applied)}"
        return self.by_key[key]

    def lookup(self, key):
        return self.by_key.get(key)


class RecoverTest(unittest.TestCase):
    def test_fresh_steps_run_once_in_order(self):
        log = [planned("s1", "mail", to="a"), planned("s2", "mail", to="b")]
        w = World(log)
        out = recover("run1", log, {"mail": Tool(w.call, idempotent=True)})
        self.assertEqual(out, {"status": "completed", "results": {"s1": "done-1", "s2": "done-2"}})
        self.assertEqual(w.applied, [{"to": "a"}, {"to": "b"}])
        self.assertEqual(w.calls, ["run1:s1", "run1:s2"])

    def test_start_is_on_record_before_the_tool_is_called(self):
        log = [planned("s1", "mail", to="a")]
        w = World(log)
        recover("run1", log, {"mail": Tool(w.call, idempotent=True)})
        self.assertEqual(w.started_before_call, [True])

    def test_completed_step_is_not_repeated_when_other_events_follow(self):
        log = [planned("s1", "refund", amount=5), started("s1"), succeeded("s1", "r-1"),
               {"type": "span_closed", "step_id": "s1"}]
        w = World(log, dedupe=False)
        out = recover("run1", log, {"refund": Tool(w.call)})
        self.assertEqual(w.calls, [])
        self.assertEqual(out["results"], {"s1": "r-1"})

    def test_unknown_outcome_of_idempotent_tool_retries_with_recorded_key(self):
        log = [planned("s1", "refund", amount=5), started("s1", "old-key")]
        w = World(log)
        w.call({"amount": 5}, "old-key")  # it happened, then the process died
        w.calls.clear()
        out = recover("run1", log, {"refund": Tool(w.call, idempotent=True)})
        self.assertEqual(w.calls, ["old-key"])
        self.assertEqual(len(w.applied), 1)
        self.assertEqual(out["results"], {"s1": "done-1"})

    def test_lookup_finds_the_action_so_it_is_not_called(self):
        log = [planned("s1", "ticket", title="x"), started("s1")]
        w = World(log, dedupe=False)
        w.call({"title": "x"}, "run1:s1")
        w.calls.clear()
        out = recover("run1", log, {"ticket": Tool(w.call, lookup=w.lookup)})
        self.assertEqual(w.calls, [])
        self.assertEqual(out["results"], {"s1": "done-1"})
        self.assertIn(succeeded("s1", "done-1"), log)

    def test_lookup_finds_nothing_so_it_is_called(self):
        log = [planned("s1", "ticket", title="x"), started("s1")]
        w = World(log, dedupe=False)
        recover("run1", log, {"ticket": Tool(w.call, lookup=w.lookup)})
        self.assertEqual(w.calls, ["run1:s1"])

    def test_unsafe_unknown_outcome_stops_for_a_human(self):
        log = [planned("s1", "sms", to="a"), planned("s2", "mail", to="b"), started("s1")]
        w = World(log, dedupe=False)
        out = recover("run1", log, {"sms": Tool(w.call), "mail": Tool(w.call)})
        self.assertEqual(out["status"], "needs_human")
        self.assertEqual(w.calls, [])
        self.assertEqual((log[-1]["type"], log[-1]["step_id"]), ("needs_human", "s1"))
        again = recover("run1", log, {"sms": Tool(w.call), "mail": Tool(w.call)})
        self.assertEqual((again["status"], w.calls), ("needs_human", []))

    def test_tracing_after_the_start_does_not_make_the_outcome_known(self):
        log = [planned("s1", "sms", to="a"), started("s1"), {"type": "span_closed", "step_id": "s1"}]
        w = World(log, dedupe=False)
        out = recover("run1", log, {"sms": Tool(w.call)})
        self.assertEqual((out["status"], w.calls), ("needs_human", []))

    def test_lookup_uses_the_key_on_record(self):
        log = [planned("s1", "ticket", title="x"), started("s1", "old-key")]
        w = World(log, dedupe=False)
        w.call({"title": "x"}, "old-key")
        w.calls.clear()
        recover("run1", log, {"ticket": Tool(w.call, lookup=w.lookup)})
        self.assertEqual(w.calls, [])

    def test_a_retry_after_a_failure_is_itself_on_record(self):
        log = [planned("s1", "sms", to="a"), started("s1"),
               {"type": "tool_failed", "step_id": "s1", "error": "rejected"}]
        w = World(log, dedupe=False)

        def lose_reply(args, key):
            w.call(args, key)
            raise TimeoutError("reply lost")

        with self.assertRaises(TimeoutError):
            recover("run1", log, {"sms": Tool(lose_reply)})
        out = recover("run1", log, {"sms": Tool(w.call)})
        self.assertEqual((out["status"], len(w.applied)), ("needs_human", 1))

    def test_recorded_failure_is_safe_to_run_again(self):
        log = [planned("s1", "sms", to="a"), started("s1"),
               {"type": "tool_failed", "step_id": "s1", "error": "rejected"}]
        w = World(log, dedupe=False)
        out = recover("run1", log, {"sms": Tool(w.call)})
        self.assertEqual((out["status"], len(w.applied)), ("completed", 1))

    def test_crash_during_recovery_then_recover_again(self):
        log = [planned("s1", "refund", amount=5)]
        w = World(log)

        def lose_reply(args, key):
            w.call(args, key)
            raise TimeoutError("reply lost")

        with self.assertRaises(TimeoutError):
            recover("run1", log, {"refund": Tool(lose_reply, idempotent=True)})
        recover("run1", log, {"refund": Tool(w.call, idempotent=True)})
        self.assertEqual(len(w.applied), 1)

    def test_second_recovery_does_nothing(self):
        log = [planned("s1", "sms", to="a")]
        w = World(log, dedupe=False)
        tools = {"sms": Tool(w.call)}
        first = recover("run1", log, tools)
        size = len(log)
        self.assertEqual(recover("run1", log, tools), first)
        self.assertEqual((len(w.applied), len(log)), (1, size))


if __name__ == "__main__":
    unittest.main()
