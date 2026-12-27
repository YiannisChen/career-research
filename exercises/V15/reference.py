import threading


class Inventory:
    def __init__(self, stock, fraud_check=lambda order_id: None):
        self._stock = stock
        self._orders = {}
        self._check = fraud_check
        self._lock = threading.Lock()

    @property
    def stock(self):
        return self._stock

    def reserve(self, order_id, qty=1):
        with self._lock:
            if order_id in self._orders:
                return True
            if self._stock < qty:
                return False
        self._check(order_id)  # slow call outside the lock, then re-check
        with self._lock:
            if order_id in self._orders:
                return True
            if self._stock < qty:
                return False
            self._orders[order_id] = qty
            self._stock -= qty
            return True

    def release(self, order_id):
        with self._lock:
            if order_id not in self._orders:
                return False
        self._check(order_id)
        with self._lock:
            qty = self._orders.pop(order_id, None)
            if qty is None:
                return False
            self._stock += qty
            return True
