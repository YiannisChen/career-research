import unittest

from solution import CardDeclined, GatewayUnavailable, PaymentClient, PaymentUnknown


class FakeGateway:
    """script: one entry per call: "ok", "lost" (charged, reply lost), "not_sent", "busy", "declined"."""

    def __init__(self, *script):
        self.script = list(script)
        self.calls = []
        self.charges = []
        self.by_key = {}

    def charge(self, order_id, amount, idempotency_key=None):
        self.calls.append(idempotency_key)
        step = self.script.pop(0) if self.script else "ok"
        if step == "not_sent":
            raise TimeoutError("request never arrived")
        if step == "busy":
            raise GatewayUnavailable("try later")
        if step == "declined":
            raise CardDeclined("no funds")
        if idempotency_key is None or idempotency_key not in self.by_key:
            self.charges.append((order_id, amount))
            receipt = f"rcpt-{len(self.charges)}"
            if idempotency_key is not None:
                self.by_key[idempotency_key] = receipt
        else:
            receipt = self.by_key[idempotency_key]
        if step == "lost":
            raise TimeoutError("reply lost")
        return receipt


class PaymentClientTest(unittest.TestCase):
    def client(self, gateway, **kwargs):
        self.slept = []
        kwargs.setdefault("jitter", lambda upper: upper)
        return PaymentClient(gateway, self.slept.append, **kwargs)

    def test_success_on_first_try_does_not_sleep(self):
        g = FakeGateway()
        self.assertEqual(self.client(g).pay("o1", 30), "rcpt-1")
        self.assertEqual(self.slept, [])

    def test_lost_reply_does_not_charge_twice(self):
        g = FakeGateway("lost", "lost")
        self.assertEqual(self.client(g).pay("o1", 30), "rcpt-1")
        self.assertEqual(g.charges, [("o1", 30)])

    def test_all_attempts_of_one_order_use_the_same_key(self):
        g = FakeGateway("not_sent", "busy", "lost")
        self.client(g).pay("o1", 30)
        self.assertEqual(len(g.calls), 4)
        self.assertEqual(len(set(g.calls)), 1)
        self.assertIsNotNone(g.calls[0])

    def test_a_new_client_paying_the_same_order_does_not_charge_again(self):
        g = FakeGateway()
        first = self.client(g).pay("o1", 30)
        second = self.client(g).pay("o1", 30)
        self.assertEqual(first, second)
        self.assertEqual(len(g.charges), 1)
        self.client(g).pay("o1", 35)  # same order, however it is priced now
        self.assertEqual(len(g.charges), 1)

    def test_different_orders_are_both_charged(self):
        g = FakeGateway()
        c = self.client(g)
        c.pay("o1", 30)
        c.pay("o2", 30)
        self.assertEqual(len(g.charges), 2)

    def test_backoff_doubles_is_capped_and_stops_before_the_last_attempt(self):
        g = FakeGateway(*["busy"] * 5)
        with self.assertRaises(PaymentUnknown):
            self.client(g, max_attempts=5).pay("o1", 30)
        self.assertEqual(len(g.calls), 5)
        self.assertEqual(self.slept, [0.5, 1.0, 2.0, 2.0])

    def test_jitter_decides_the_actual_delay(self):
        g = FakeGateway("busy", "busy")
        self.client(g, jitter=lambda upper: upper / 4).pay("o1", 30)
        self.assertEqual(self.slept, [0.125, 0.25])

    def test_exhausted_attempts_report_order_and_key(self):
        g = FakeGateway(*["lost"] * 3)
        with self.assertRaises(PaymentUnknown) as ctx:
            self.client(g, max_attempts=3).pay("o9", 5)
        self.assertEqual(ctx.exception.order_id, "o9")
        self.assertEqual(ctx.exception.idempotency_key, g.calls[0])
        self.assertEqual(len(g.charges), 1)

    def test_declined_card_is_not_retried(self):
        g = FakeGateway("declined")
        with self.assertRaises(CardDeclined):
            self.client(g).pay("o1", 30)
        self.assertEqual(len(g.calls), 1)
        self.assertEqual(self.slept, [])

    def test_unexpected_error_is_not_retried(self):
        class Broken(FakeGateway):
            def charge(self, order_id, amount, idempotency_key=None):
                self.calls.append(idempotency_key)
                raise ValueError("bug")

        g = Broken()
        with self.assertRaises(ValueError):
            self.client(g).pay("o1", 30)
        self.assertEqual(len(g.calls), 1)
        self.assertEqual(self.slept, [])


if __name__ == "__main__":
    unittest.main()
