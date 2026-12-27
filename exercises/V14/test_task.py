import os
import tempfile
import unittest
from unittest import mock

from solution import DurableKV


class DurableKVTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.log = os.path.join(self.dir, "kv.log")
        patcher = mock.patch("os.fsync")
        self.fsync = patcher.start()
        self.addCleanup(patcher.stop)

    def open(self):
        kv = DurableKV(self.dir)
        self.addCleanup(kv.close)
        return kv

    def read(self):
        with open(self.log, "rb") as f:
            return f.read()

    def write(self, data):
        with open(self.log, "wb") as f:
            f.write(data)

    def test_put_get_delete_in_one_process(self):
        kv = self.open()
        self.assertIsNone(kv.get("a"))
        kv.put("a", "1")
        kv.put("a", "2")
        self.assertEqual(kv.get("a"), "2")
        self.assertIs(kv.delete("a"), True)
        self.assertIs(kv.delete("a"), False)
        self.assertEqual(kv.get("a", "none"), "none")

    def test_state_survives_reopen(self):
        kv = self.open()
        kv.put("a", "line1\nline2 中文")
        kv.put("", "")
        kv.put("b", "x")
        kv.close()
        kv = self.open()
        self.assertEqual(kv.get("a"), "line1\nline2 中文")
        self.assertEqual(kv.get(""), "")
        self.assertEqual(kv.get("b"), "x")

    def test_delete_is_still_deleted_after_replay_and_key_can_return(self):
        kv = self.open()
        kv.put("a", "1")
        kv.put("b", "2")
        kv.delete("a")
        kv.close()
        kv = self.open()
        self.assertIsNone(kv.get("a"))
        self.assertEqual(kv.get("b"), "2")
        kv.put("a", "3")
        kv.close()
        self.assertEqual(self.open().get("a"), "3")

    def test_log_is_append_only(self):
        kv = self.open()
        kv.put("a", "1")
        before = self.read()
        kv.put("a", "2")
        kv.delete("a")
        after = self.read()
        self.assertTrue(after.startswith(before))
        self.assertGreater(len(after), len(before))

    def test_every_write_is_forced_to_disk(self):
        kv = self.open()
        sizes = []  # file size seen by each fsync: data still in a user-space buffer does not count
        self.fsync.side_effect = lambda fd: sizes.append(os.fstat(getattr(fd, "fileno", lambda: fd)()).st_size)
        for write in (lambda: kv.put("a", "1"), lambda: kv.delete("a")):
            sizes.clear()
            write()
            self.assertIn(os.path.getsize(self.log), sizes)

    def test_torn_last_record_is_ignored_at_every_cut_point(self):
        kv = self.open()
        kv.put("a", "1")
        first = self.read()
        kv.put("b", "value-2")
        both = self.read()
        kv.close()
        for cut in range(len(first) + 1, len(both)):
            self.write(both[:cut])
            kv = self.open()
            self.assertEqual((kv.get("a"), kv.get("b")), ("1", None), f"cut at {cut}")
            kv.close()

    def test_torn_delete_leaves_the_key(self):
        kv = self.open()
        kv.put("a", "1")
        kv.delete("a")
        kv.close()
        self.write(self.read()[:-1])
        self.assertEqual(self.open().get("a"), "1")

    def test_junk_tail_is_ignored_and_later_writes_survive(self):
        kv = self.open()
        kv.put("a", "1")
        kv.close()
        self.write(self.read() + b"\x00\x00\xff garbage")
        kv = self.open()
        self.assertEqual(kv.get("a"), "1")
        kv.put("c", "3")
        kv.close()
        kv = self.open()
        self.assertEqual((kv.get("a"), kv.get("c")), ("1", "3"))


if __name__ == "__main__":
    unittest.main()
