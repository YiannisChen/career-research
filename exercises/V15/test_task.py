import threading
import unittest

from solution import Inventory


def meet(parties):
    """A fraud check that lines threads up so they overlap; gives up after 0.1s if they cannot."""
    barrier = threading.Barrier(parties)

    def check(order_id):
        try:
            barrier.wait(timeout=0.1)
        except threading.BrokenBarrierError:
            pass

    return check


def run_together(*calls):
    results, errors = [None] * len(calls), []

    def run(i, call):
        try:
            results[i] = call()
        except Exception as e:  # surfaced by the test
            errors.append(e)

    threads = [threading.Thread(target=run, args=(i, c), daemon=True) for i, c in enumerate(calls)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=2)
    if any(t.is_alive() for t in threads):
        raise AssertionError("threads are stuck (deadlock?)")
    if errors:
        raise AssertionError(f"exception in a thread: {errors[0]!r}")
    return results


class InventoryTest(unittest.TestCase):
    def test_single_thread_reserve_and_release(self):
        inv = Inventory(2)
        self.assertTrue(inv.reserve("a", 2))
        self.assertFalse(inv.reserve("b"))
        self.assertTrue(inv.release("a"))
        self.assertFalse(inv.release("a"))
        self.assertEqual(inv.stock, 2)

    def test_last_item_is_sold_only_once(self):
        inv = Inventory(1, meet(2))
        results = run_together(lambda: inv.reserve("a"), lambda: inv.reserve("b"))
        self.assertEqual(sorted(results), [False, True])
        self.assertEqual(inv.stock, 0)

    def test_many_buyers_never_oversell_or_lose_updates(self):
        inv = Inventory(3, meet(8))
        results = run_together(*[lambda i=i: inv.reserve(f"o{i}") for i in range(8)])
        self.assertEqual(results.count(True), 3)
        self.assertEqual(inv.stock, 0)

    def test_concurrent_retry_of_one_order_takes_stock_once(self):
        inv = Inventory(5, meet(2))
        results = run_together(lambda: inv.reserve("same"), lambda: inv.reserve("same"))
        self.assertEqual(results, [True, True])
        self.assertEqual(inv.stock, 4)

    def test_concurrent_release_returns_stock_once(self):
        gate = {"check": lambda order_id: None}
        inv = Inventory(5, lambda order_id: gate["check"](order_id))
        inv.reserve("a", 2)
        gate["check"] = meet(2)
        results = run_together(lambda: inv.release("a"), lambda: inv.release("a"))
        self.assertEqual(sorted(results), [False, True])
        self.assertEqual(inv.stock, 5)

    def test_failed_check_changes_nothing(self):
        def reject(order_id):
            raise RuntimeError("blocked")

        inv = Inventory(1, reject)
        with self.assertRaises(RuntimeError):
            inv.reserve("a")
        self.assertEqual(inv.stock, 1)
        self.assertEqual(run_together(lambda: inv.release("a")), [False])

    def test_every_new_reservation_and_release_is_checked(self):
        seen = []
        inv = Inventory(2, lambda order_id: seen.append((order_id, inv.stock)))
        inv.reserve("a")
        inv.release("a")
        self.assertEqual(seen, [("a", 2), ("a", 1)])  # checked before the change takes effect


if __name__ == "__main__":
    unittest.main()
