class TokenBucket:
    def __init__(self, capacity, refill_rate, clock):
        if capacity <= 0 or refill_rate <= 0:
            raise ValueError("capacity and refill_rate must be positive")
        self.capacity, self.rate, self.clock = capacity, refill_rate, clock
        self._buckets = {}  # key -> (tokens, updated_at)

    def _refill(self, key):
        now = self.clock()
        tokens, at = self._buckets.get(key, (self.capacity, now))
        tokens = min(self.capacity, tokens + max(0.0, now - at) * self.rate)
        self._buckets[key] = (tokens, max(at, now))
        return tokens

    def _check(self, cost):
        if cost <= 0 or cost > self.capacity:
            raise ValueError("cost out of range")

    def allow(self, key, cost=1):
        self._check(cost)
        tokens = self._refill(key)
        if tokens < cost:
            return False
        self._buckets[key] = (tokens - cost, self._buckets[key][1])
        return True

    def retry_after(self, key, cost=1):
        self._check(cost)
        deficit = cost - self._refill(key)
        if deficit <= 0:
            return 0.0
        # after a clock rollback nothing is credited until the clock catches up again
        return max(0.0, self._buckets[key][1] - self.clock()) + deficit / self.rate
