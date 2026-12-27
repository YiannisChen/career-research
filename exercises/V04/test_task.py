import unittest

from solution import TaskQueue


class TaskQueueBehaviourTest(unittest.TestCase):
    def test_new_queue_is_empty_even_after_another_queue_was_used(self):
        first = TaskQueue()
        first.add("img-from-first")
        second = TaskQueue()
        self.assertIsNone(second.claim())

    def test_each_queue_claims_its_own_task(self):
        a, b = TaskQueue(), TaskQueue()
        a.add("a1")
        b.add("b1")
        self.assertEqual(b.claim(), "b1")
        self.assertEqual(a.claim(), "a1")

    def test_history_of_one_task_does_not_contain_other_tasks_events(self):
        q = TaskQueue()
        q.add("h1")
        q.add("h2")
        self.assertEqual(q.history("h1"), ["added"])
        self.assertEqual(q.history("h2"), ["added"])

    def test_given_history_is_kept_and_caller_list_is_not_modified(self):
        q = TaskQueue()
        earlier = ["uploaded"]
        q.add("h3", history=earlier)
        self.assertEqual(q.history("h3"), ["uploaded", "added"])
        self.assertEqual(earlier, ["uploaded"])

    def test_task_is_claimed_at_most_max_attempts_times(self):
        q = TaskQueue(max_attempts=2)
        q.add("r1")
        claims = 0
        while claims < 10 and q.claim() is not None:
            claims += 1
            q.fail("r1")
        self.assertEqual(claims, 2)
        self.assertEqual(q.status("r1"), "dead")

    def test_single_attempt_queue_does_not_retry(self):
        q = TaskQueue(max_attempts=1)
        q.add("r2")
        q.claim()
        self.assertEqual(q.fail("r2"), "dead")

    def test_duplicate_add_is_refused(self):
        q = TaskQueue()
        self.assertTrue(q.add("d1"))
        self.assertFalse(q.add("d1"))

    def test_completed_task_cannot_be_completed_again(self):
        q = TaskQueue()
        q.add("c1")
        q.claim()
        q.complete("c1")
        with self.assertRaises(ValueError):
            q.complete("c1")


if __name__ == "__main__":
    unittest.main()
