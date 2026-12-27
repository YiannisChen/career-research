"""Inventory service. Warehouse reports negative stock after busy sales."""


class Inventory:
    """Threads share one Inventory.

    fraud_check(order_id) is an injected slow external call. It must be called for
    every new reservation and every release, before the change takes effect; if it
    raises, nothing changes and the exception reaches the caller.
    """

    def __init__(self, stock, fraud_check=lambda order_id: None):
        self._stock = stock
        self._orders = {}  # order_id -> reserved quantity
        self._check = fraud_check

    @property
    def stock(self):
        return self._stock

    def reserve(self, order_id, qty=1):
        """Reserve qty units. False if there is not enough stock.

        Retrying an order that already holds a reservation returns True and takes nothing more.
        """
        if order_id in self._orders:
            return True
        if self._stock < qty:
            return False
        self._check(order_id)
        remaining = self._stock - qty
        self._orders[order_id] = qty
        self._stock = remaining
        return True

    def release(self, order_id):
        """Give the reserved units back. False if the order holds nothing."""
        qty = self._orders.get(order_id)
        if qty is None:
            return False
        self._check(order_id)
        self._stock += qty
        self._orders.pop(order_id, None)
        return True
