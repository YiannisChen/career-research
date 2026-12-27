"""V08: per-key token bucket with an injected clock."""


class TokenBucket:
    """Each key has its own bucket.

    A bucket holds at most `capacity` tokens, starts full and gains `refill_rate`
    tokens per second, continuously (fractions count). `clock()` returns seconds.
    Do not call time.time / time.monotonic / sleep inside the class.
    """

    def __init__(self, capacity, refill_rate, clock):
        """Raise ValueError unless capacity > 0 and refill_rate > 0."""
        raise NotImplementedError

    def allow(self, key, cost=1):
        """Take `cost` tokens and return True, or return False and take nothing.

        Raise ValueError if cost <= 0 or cost > capacity.
        If the clock goes backwards, no tokens are added or removed for that period,
        and the same stretch of time must not be credited twice later.
        """
        raise NotImplementedError

    def retry_after(self, key, cost=1):
        """Seconds until allow(key, cost) would succeed (0.0 if it would now). Takes nothing."""
        raise NotImplementedError
