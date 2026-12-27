"""V02: Counter and RecentCounter. Standard library only."""


class Counter:
    """A counter that moves by a fixed step and can return to where it started."""

    def __init__(self, start=0, step=1):
        """Raise ValueError if step is not positive."""
        raise NotImplementedError

    def increment(self):
        """Add step and return the new value."""
        raise NotImplementedError

    def get(self):
        """Return the current value."""
        raise NotImplementedError

    def reset(self):
        """Go back to the start value."""
        raise NotImplementedError


class RecentCounter:
    """Count the pings that fall inside a time window."""

    def __init__(self, window=3000):
        raise NotImplementedError

    def ping(self, t):
        """Record a request at time t (ms) and return how many requests lie in [t - window, t].

        t must be strictly greater than the previous accepted t; otherwise raise
        ValueError and leave the state unchanged. Old entries must not be kept forever.
        """
        raise NotImplementedError

    def __len__(self):
        """Number of timestamps currently stored."""
        raise NotImplementedError
