import unittest

from solution import Tool, run_agent


def scripted(*actions):
    """A fake model that replays actions and remembers what it was shown."""
    script = list(actions)

    def model(messages):
        model.seen.append(list(messages))
        return script.pop(0) if script else {"type": "final", "content": "script ended"}

    model.seen = []
    return model


def call(name, **args):
    return {"type": "tool_call", "name": name, "args": args}


FINAL = {"type": "final", "content": "ok"}


class AgentLoopTest(unittest.TestCase):
    def setUp(self):
        self.refunds, self.asked = [], []
        self.tools = {
            "get_order": Tool(lambda order_id: {"id": order_id, "paid": 30}, {"order_id": int}),
            "refund": Tool(lambda order_id, amount: self.refunds.append((order_id, amount)) or "refunded",
                           {"order_id": int, "amount": int}, writes=True),
            "broken": Tool(lambda: 1 / 0),
        }

    def run_with(self, model, allow=True, **kwargs):
        def approve(name, args):
            self.asked.append((name, args))
            return allow

        return run_agent(model, self.tools, "refund order 7", approve, **kwargs)

    def tool_messages(self, result):
        return [m for m in result["messages"] if m["role"] == "tool"]

    def test_final_answer_without_tools(self):
        out = self.run_with(scripted(FINAL))
        self.assertEqual((out["status"], out["answer"]), ("done", "ok"))
        self.assertEqual(out["messages"], [{"role": "user", "content": "refund order 7"}])

    def test_tool_result_is_shown_to_the_model(self):
        model = scripted(call("get_order", order_id=7), FINAL)
        out = self.run_with(model)
        self.assertEqual(model.seen[1][-2], {"role": "assistant", "name": "get_order", "args": {"order_id": 7}})
        self.assertEqual(model.seen[1][-1], {"role": "tool", "name": "get_order", "ok": True,
                                             "content": {"id": 7, "paid": 30}})
        self.assertEqual(out["status"], "done")
        self.assertEqual(self.asked, [])

    def test_unknown_tool_is_reported_and_loop_continues(self):
        out = self.run_with(scripted(call("delete_all"), FINAL))
        self.assertFalse(self.tool_messages(out)[0]["ok"])
        self.assertIsInstance(self.tool_messages(out)[0]["content"], str)
        self.assertEqual(out["status"], "done")

    def test_bad_arguments_do_not_run_the_tool_or_ask_for_approval(self):
        bad = [call("refund", order_id=7), call("refund", order_id=7, amount="30"),
               call("refund", order_id=7, amount=True), call("refund", order_id=7, amount=30, force=1)]
        out = self.run_with(scripted(*bad, FINAL), max_steps=10)
        self.assertEqual([m["ok"] for m in self.tool_messages(out)], [False] * 4)
        self.assertEqual((self.refunds, self.asked), ([], []))

    def test_bad_arguments_do_not_run_a_read_only_tool_either(self):
        ran = []
        self.tools["find"] = Tool(lambda order_id=0, extra=0: ran.append(order_id), {"order_id": int})
        bad = [call("find"), call("find", order_id="7"), call("find", order_id=7, extra=1)]
        out = self.run_with(scripted(*bad, FINAL), max_steps=10)
        self.assertEqual([m["ok"] for m in self.tool_messages(out)], [False] * 3)
        self.assertEqual(ran, [])

    def test_error_results_are_strings(self):
        bad = [call("delete_all"), call("refund", order_id=7), call("broken"),
               call("refund", order_id=7, amount=1)]
        out = self.run_with(scripted(*bad, FINAL), allow=False, max_steps=10)
        self.assertEqual([type(m["content"]) for m in self.tool_messages(out)], [str] * 4)

    def test_final_answer_on_the_last_allowed_call_counts(self):
        out = self.run_with(scripted(call("get_order", order_id=7), FINAL), max_steps=2)
        self.assertEqual((out["status"], out["answer"]), ("done", "ok"))

    def test_tool_exception_becomes_an_error_result(self):
        out = self.run_with(scripted(call("broken"), FINAL))
        self.assertFalse(self.tool_messages(out)[0]["ok"])
        self.assertEqual(out["status"], "done")

    def test_write_tool_runs_after_approval(self):
        self.run_with(scripted(call("refund", order_id=7, amount=30), FINAL))
        self.assertEqual(self.asked, [("refund", {"order_id": 7, "amount": 30})])
        self.assertEqual(self.refunds, [(7, 30)])

    def test_refused_write_tool_does_not_run(self):
        out = self.run_with(scripted(call("refund", order_id=7, amount=30), FINAL), allow=False)
        self.assertEqual(self.refunds, [])
        self.assertFalse(self.tool_messages(out)[0]["ok"])

    def test_approval_is_asked_for_every_write_call(self):
        twice = call("refund", order_id=7, amount=1)
        self.run_with(scripted(twice, twice, FINAL))
        self.assertEqual(len(self.asked), 2)

    def test_truthy_but_not_true_approval_is_refused(self):
        run_agent(scripted(call("refund", order_id=7, amount=30), FINAL), self.tools, "t",
                  lambda name, args: "no")
        self.assertEqual(self.refunds, [])

    def test_step_budget_limits_model_calls(self):
        model = scripted(*[call("get_order", order_id=7)] * 20)
        out = self.run_with(model, max_steps=3)
        self.assertEqual((out["status"], out["answer"]), ("max_steps", None))
        self.assertEqual(len(model.seen), 3)


if __name__ == "__main__":
    unittest.main()
