"""V09: LRU cache.

get and put must both be O(1). Do not use collections.OrderedDict or functools.lru_cache/cache,
and do not rely on the insertion order of dict: maintain the recency order yourself.
"""


class LRUCache:
    def __init__(self, capacity):
        """Raise ValueError if capacity < 1."""
        raise NotImplementedError

    def get(self, key, default=None):
        """Return the value and mark the key as most recently used; default if absent."""
        raise NotImplementedError

    def put(self, key, value):
        """Insert or update and mark as most recently used.

        When a new key would exceed capacity, evict the least recently used one.
        """
        raise NotImplementedError

    def __len__(self):
        raise NotImplementedError
