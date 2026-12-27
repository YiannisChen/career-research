import unittest

from solution import TokenBucket


class TokenBucketTest(unittest.TestCase):
    def setUp(self):
        self.now = 100.0

    def bucket(self, capacity=3, rate=2.0):
        return TokenBucket(capacity, rate, lambda: self.now)

    def test_starts_full_and_allows_a_burst_of_capacity(self):
        b = self.bucket()
        self.assertEqual([b.allow("a") for _ in range(4)], [True, True, True, False])

    def test_refills_continuously(self):
        b = self.bucket()
        for _ in range(3):
            b.allow("a")
        self.now += 0.25
        self.assertFalse(b.allow("a"))
        self.now += 0.25
        self.assertTrue(b.allow("a"))
        self.assertFalse(b.allow("a"))

    def test_never_holds_more_than_capacity(self):
        b = self.bucket()
        b.allow("a")
        self.now += 1000
        self.assertEqual([b.allow("a") for _ in range(4)], [True, True, True, False])

    def test_rejected_request_takes_nothing(self):
        b = self.bucket()
        b.allow("a", cost=2)
        self.assertFalse(b.allow("a", cost=2))
        self.assertTrue(b.allow("a", cost=1))

    def test_keys_are_independent(self):
        b = self.bucket(capacity=1)
        self.assertTrue(b.allow("a"))
        self.assertTrue(b.allow("b"))
        self.assertFalse(b.allow("a"))

    def test_retry_after_is_exact_and_does_not_consume(self):
        b = self.bucket()
        self.assertEqual(b.retry_after("a"), 0.0)
        for _ in range(3):
            self.assertTrue(b.allow("a"))
        self.assertAlmostEqual(b.retry_after("a", cost=2), 1.0)
        self.assertAlmostEqual(b.retry_after("a", cost=2), 1.0)
        self.now += 1.0
        self.assertEqual(b.retry_after("a", cost=2), 0.0)
        self.assertTrue(b.allow("a", cost=2))

    def test_clock_going_backwards_gives_no_free_tokens(self):
        b = self.bucket(capacity=2, rate=1.0)
        b.allow("a", cost=2)
        self.now -= 50
        self.assertFalse(b.allow("a"))
        self.now += 50
        self.assertFalse(b.allow("a"))
        self.now += 1
        self.assertTrue(b.allow("a"))

    def test_retry_after_counts_the_time_the_clock_has_to_catch_up(self):
        b = self.bucket(capacity=2, rate=1.0)
        b.allow("a", cost=2)
        self.now -= 10
        self.assertAlmostEqual(b.retry_after("a"), 11.0)

    def test_invalid_arguments(self):
        for capacity, rate in ((0, 1), (1, 0), (-1, 1)):
            with self.assertRaises(ValueError):
                self.bucket(capacity, rate)
        b = self.bucket()
        for cost in (0, -1, 4):
            with self.assertRaises(ValueError):
                b.allow("a", cost=cost)


if __name__ == "__main__":
    unittest.main()
