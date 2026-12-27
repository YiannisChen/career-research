"""Payment client (fixed).

The gateway is injected:
    gateway.charge(order_id, amount, idempotency_key=None) -> receipt
- It may raise TimeoutError; the charge may or may not have been made.
- It may raise GatewayUnavailable; the charge was not made, try again later.
- It may raise CardDeclined; a final answer.
- If it receives an idempotency_key it has already processed, it returns the
  original receipt and charges nothing.
"""
import random


class GatewayUnavailable(Exception):
    pass


class CardDeclined(Exception):
    pass


class PaymentUnknown(Exception):
    """All attempts are used up and it is not known whether the customer was charged."""

    def __init__(self, order_id, idempotency_key=None):
        super().__init__(f"payment state unknown for order {order_id}")
        self.order_id = order_id
        self.idempotency_key = idempotency_key


class PaymentClient:
    """Contract:

    - one order is charged at most once, even if pay() is called again later,
      by this process or by a new one;
    - TimeoutError and GatewayUnavailable are retried, at most max_attempts calls in total;
    - before retry number n (n = 1, 2, ...) call sleep(jitter(min(max_delay, base_delay * 2 ** (n - 1))));
      do not sleep after the last attempt;
    - CardDeclined, and any other exception, is passed to the caller at once without retrying;
    - when attempts run out raise PaymentUnknown carrying the order id and the key used.
    """

    def __init__(self, gateway, sleep, max_attempts=4, base_delay=0.5, max_delay=2.0,
                 jitter=lambda upper: random.uniform(0, upper)):
        self.gateway = gateway
        self.sleep = sleep
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.jitter = jitter

    def pay(self, order_id, amount):
        key = f"charge:{order_id}"
        for attempt in range(1, self.max_attempts + 1):
            try:
                return self.gateway.charge(order_id, amount, idempotency_key=key)
            except (TimeoutError, GatewayUnavailable):
                if attempt == self.max_attempts:
                    break
                self.sleep(self.jitter(min(self.max_delay, self.base_delay * 2 ** (attempt - 1))))
        raise PaymentUnknown(order_id, key)
