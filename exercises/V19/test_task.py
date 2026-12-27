import unittest

from solution import JobStore, StaleLease


class JobStoreTest(unittest.TestCase):
    def setUp(self):
        self.now = 1000.0
        self.store = JobStore(lambda: self.now, lease_seconds=10, max_attempts=3)

    def test_claim_and_complete(self):
        self.assertIsNone(self.store.claim("w1"))
        self.assertTrue(self.store.add("j"))
        self.assertFalse(self.store.add("j"))
        lease = self.store.claim("w1")
        self.assertEqual((lease.job_id, lease.attempt), ("j", 1))
        self.assertIsNone(self.store.claim("w2"))
        self.assertIsNone(self.store.result("j"))
        self.store.complete("j", lease.token, "r")
        self.assertEqual((self.store.status("j"), self.store.result("j")), ("done", "r"))
        self.assertIsNone(self.store.claim("w2"))

    def test_new_jobs_go_out_in_add_order(self):
        for j in ("a", "b", "c"):
            self.store.add(j)
        self.assertEqual([self.store.claim("w").job_id for _ in range(3)], ["a", "b", "c"])

    def test_expired_job_is_redelivered_with_a_larger_token(self):
        self.store.add("j")
        first = self.store.claim("w1")
        self.now += 9.5
        self.assertIsNone(self.store.claim("w2"))
        self.now += 0.5
        self.assertEqual(self.store.status("j"), "pending")
        second = self.store.claim("w2")
        self.assertEqual(second.attempt, 2)
        self.assertGreater(second.token, first.token)

    def test_stale_worker_cannot_write_after_redelivery(self):
        self.store.add("j")
        old = self.store.claim("w1")
        self.now += 11
        new = self.store.claim("w2")
        for stale in (lambda: self.store.complete("j", old.token, "old"),
                      lambda: self.store.fail("j", old.token),
                      lambda: self.store.heartbeat("j", old.token)):
            with self.assertRaises(StaleLease):
                stale()
        self.assertEqual(self.store.status("j"), "running")
        self.store.complete("j", new.token, "new")
        with self.assertRaises(StaleLease):
            self.store.complete("j", old.token, "old")
        self.assertEqual(self.store.result("j"), "new")

    def test_expired_lease_is_rejected_even_if_nobody_reclaimed_it(self):
        self.store.add("j")
        lease = self.store.claim("w1")
        self.now += 10
        with self.assertRaises(StaleLease):
            self.store.complete("j", lease.token, "late")
        self.assertIsNone(self.store.result("j"))

    def test_expired_lease_cannot_heartbeat_or_fail(self):
        self.store.add("j")
        lease = self.store.claim("w1")
        self.now += 10
        with self.assertRaises(StaleLease):
            self.store.heartbeat("j", lease.token)
        self.store.add("k")
        self.store.claim("w1")  # "j", redelivered or not, is still unfinished
        other = self.store.claim("w1")
        self.now += 10
        with self.assertRaises(StaleLease):
            self.store.fail(other.job_id, other.token)

    def test_every_write_is_rejected_after_expiry_without_a_status_call(self):
        for name in ("heartbeat", "fail"):
            self.store.add(name)
            lease = self.store.claim("w")
            self.now += 10
            with self.assertRaises(StaleLease):
                getattr(self.store, name)(name, lease.token)

    def test_token_is_useless_once_the_job_was_given_back(self):
        self.store.add("j")
        lease = self.store.claim("w")
        self.store.fail("j", lease.token)
        with self.assertRaises(StaleLease):
            self.store.complete("j", lease.token, "late")
        self.assertEqual((self.store.status("j"), self.store.result("j")), ("pending", None))

    def test_heartbeat_extends_from_now(self):
        self.store.add("j")
        lease = self.store.claim("w1")
        for _ in range(3):
            self.now += 8
            self.store.heartbeat("j", lease.token)
        self.now += 9
        self.assertEqual(self.store.status("j"), "running")
        self.now += 1
        self.assertEqual(self.store.status("j"), "pending")

    def test_tokens_increase_across_jobs(self):
        self.store.add("a")
        self.store.add("b")
        self.assertLess(self.store.claim("w").token, self.store.claim("w").token)

    def test_dead_after_max_attempts_by_failing(self):
        self.store.add("j")
        for _ in range(3):
            self.store.fail("j", self.store.claim("w").token)
        self.assertEqual(self.store.status("j"), "dead")
        self.assertIsNone(self.store.claim("w"))

    def test_dead_after_max_attempts_by_expiry(self):
        self.store.add("j")
        for _ in range(3):
            self.assertIsNotNone(self.store.claim("w"))
            self.now += 10
        self.assertEqual(self.store.status("j"), "dead")
        self.assertIsNone(self.store.claim("w"))

    def test_completed_job_cannot_be_completed_again(self):
        self.store.add("j")
        lease = self.store.claim("w")
        self.store.complete("j", lease.token, 1)
        with self.assertRaises(StaleLease):
            self.store.complete("j", lease.token, 2)
        self.now += 100
        self.assertEqual((self.store.status("j"), self.store.result("j")), ("done", 1))


if __name__ == "__main__":
    unittest.main()
