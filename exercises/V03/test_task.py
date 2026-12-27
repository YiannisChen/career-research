import unittest

from solution import InvalidTransition, TaskQueue


class TaskQueueTest(unittest.TestCase):
    def test_claim_on_empty_queue_returns_none(self):
        self.assertIsNone(TaskQueue().claim())

    def test_tasks_are_claimed_in_fifo_order(self):
        q = TaskQueue()
        for t in "abc":
            self.assertTrue(q.add(t))
        self.assertEqual([q.claim(), q.claim(), q.claim(), q.claim()], ["a", "b", "c", None])

    def test_duplicate_add_is_refused_in_every_state(self):
        q = TaskQueue()
        q.add("a")
        self.assertFalse(q.add("a"))
        q.claim()
        self.assertFalse(q.add("a"))
        q.complete("a")
        self.assertFalse(q.add("a"))
        self.assertIsNone(q.claim())

    def test_dead_task_cannot_be_added_again(self):
        q = TaskQueue(max_attempts=1)
        q.add("a")
        q.claim()
        q.fail("a")
        self.assertFalse(q.add("a"))
        self.assertIsNone(q.claim())

    def test_status_follows_the_lifecycle(self):
        q = TaskQueue()
        q.add("a")
        self.assertEqual(q.status("a"), "pending")
        q.claim()
        self.assertEqual(q.status("a"), "running")
        q.complete("a")
        self.assertEqual(q.status("a"), "done")

    def test_failed_task_goes_to_the_back_of_the_queue(self):
        q = TaskQueue()
        q.add("a")
        q.add("b")
        q.claim()
        self.assertEqual(q.fail("a"), "pending")
        self.assertEqual([q.claim(), q.claim()], ["b", "a"])

    def test_task_is_dead_after_exactly_max_attempts(self):
        q = TaskQueue(max_attempts=3)
        q.add("a")
        results = []
        for _ in range(3):
            self.assertEqual(q.claim(), "a")
            results.append(q.fail("a"))
        self.assertEqual(results, ["pending", "pending", "dead"])
        self.assertIsNone(q.claim())

    def test_unknown_id_raises_key_error(self):
        q = TaskQueue()
        for op in (q.complete, q.fail, q.status):
            with self.assertRaises(KeyError):
                op("nope")

    def test_double_complete_raises(self):
        q = TaskQueue()
        q.add("a")
        q.claim()
        q.complete("a")
        with self.assertRaises(InvalidTransition):
            q.complete("a")
        with self.assertRaises(InvalidTransition):
            q.fail("a")

    def test_pending_task_cannot_be_completed_or_failed(self):
        q = TaskQueue()
        q.add("a")
        with self.assertRaises(InvalidTransition):
            q.complete("a")
        with self.assertRaises(InvalidTransition):
            q.fail("a")
        self.assertEqual(q.claim(), "a")

    def test_max_attempts_must_be_positive(self):
        with self.assertRaises(ValueError):
            TaskQueue(max_attempts=0)

    def test_queues_do_not_share_state(self):
        a, b = TaskQueue(), TaskQueue()
        a.add("x")
        self.assertIsNone(b.claim())


if __name__ == "__main__":
    unittest.main()
