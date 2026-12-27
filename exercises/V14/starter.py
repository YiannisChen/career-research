"""V14: a key-value store that survives restarts."""


class DurableKV:
    """Keys are str, values are str (any characters, including newlines).

    All data lives in one file, <directory>/kv.log, which only grows: existing
    bytes are never rewritten by put/delete. When put or delete returns, the change
    has been forced to disk (call it as os.fsync(...)).

    Opening the store rebuilds the state from the file. A crash may leave the last
    record only partly written (even one byte short) or followed by junk: that tail
    is discarded, every earlier record is kept, and later writes must still be
    readable after another restart.
    """

    def __init__(self, directory):
        raise NotImplementedError

    def put(self, key, value):
        raise NotImplementedError

    def get(self, key, default=None):
        raise NotImplementedError

    def delete(self, key):
        """Return True if the key existed."""
        raise NotImplementedError

    def close(self):
        raise NotImplementedError
