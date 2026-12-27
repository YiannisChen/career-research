import unittest

from solution import Counter, RecentCounter


class CounterTest(unittest.TestCase):
    def test_increment_returns_new_value(self):
        c = Counter()
        self.assertEqual(c.get(), 0)
        self.assertEqual(c.increment(), 1)
        self.assertEqual(c.increment(), 2)
        self.assertEqual(c.get(), 2)

    def test_reset_returns_to_start_not_zero(self):
        c = Counter(start=10, step=5)
        c.increment()
        self.assertEqual(c.get(), 15)
        c.reset()
        self.assertEqual(c.get(), 10)

    def test_instances_are_independent(self):
        a, b = Counter(), Counter()
        a.increment()
        self.assertEqual(b.get(), 0)

    def test_non_positive_step_is_rejected(self):
        for step in (0, -1):
            with self.assertRaises(ValueError):
                Counter(step=step)


class RecentCounterTest(unittest.TestCase):
    def test_basic_sequence(self):
        r = RecentCounter()
        self.assertEqual([r.ping(t) for t in (1, 100, 3001, 3002)], [1, 2, 3, 3])

    def test_exact_window_boundary_is_included(self):
        r = RecentCounter()
        r.ping(1)
        self.assertEqual(r.ping(3001), 2)

    def test_one_past_boundary_is_excluded(self):
        r = RecentCounter()
        r.ping(1)
        self.assertEqual(r.ping(3002), 1)

    def test_many_entries_expire_at_once_and_are_dropped(self):
        r = RecentCounter()
        for t in range(1, 101):
            r.ping(t)
        self.assertEqual(r.ping(100000), 1)
        self.assertEqual(len(r), 1)

    def test_custom_window(self):
        r = RecentCounter(window=10)
        self.assertEqual([r.ping(t) for t in (0, 10, 11)], [1, 2, 2])

    def test_non_increasing_time_is_rejected_without_changing_state(self):
        r = RecentCounter()
        r.ping(50)
        for bad in (50, 49):
            with self.assertRaises(ValueError):
                r.ping(bad)
        self.assertEqual(len(r), 1)
        self.assertEqual(r.ping(51), 2)


if __name__ == "__main__":
    unittest.main()
