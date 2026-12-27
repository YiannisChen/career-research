import json
import os
import zlib


class DurableKV:
    def __init__(self, directory):
        path = os.path.join(directory, "kv.log")
        self._data = {}
        good = 0
        if os.path.exists(path):
            with open(path, "rb") as f:
                for line in f:
                    record = self._decode(line)
                    if record is None:
                        break
                    self._apply(record)
                    good += len(line)
            os.truncate(path, good)
        self._file = open(path, "ab")

    @staticmethod
    def _decode(line):
        if not line.endswith(b"\n"):
            return None
        checksum, _, body = line[:-1].partition(b" ")
        if checksum != b"%08x" % zlib.crc32(body):
            return None
        return json.loads(body)

    def _apply(self, record):
        if record[0] == "put":
            self._data[record[1]] = record[2]
        else:
            self._data.pop(record[1], None)

    def _write(self, record):
        body = json.dumps(record).encode()
        self._file.write(b"%08x %s\n" % (zlib.crc32(body), body))
        self._file.flush()
        os.fsync(self._file.fileno())
        self._apply(record)

    def put(self, key, value):
        self._write(["put", key, value])

    def get(self, key, default=None):
        return self._data.get(key, default)

    def delete(self, key):
        if key not in self._data:
            return False
        self._write(["del", key])
        return True

    def close(self):
        self._file.close()
