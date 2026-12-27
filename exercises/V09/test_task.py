import ast
import inspect
import random
import time
import unittest

import solution
from solution import LRUCache


class LRUCacheTest(unittest.TestCase):
    def test_get_missing_returns_default(self):
        c = LRUCache(1)
        self.assertIsNone(c.get("x"))
        self.assertEqual(c.get("x", -1), -1)

    def test_evicts_least_recently_used(self):
        c = LRUCache(2)
        c.put("a", 1)
        c.put("b", 2)
        c.put("c", 3)
        self.assertIsNone(c.get("a"))
        self.assertEqual((c.get("b"), c.get("c")), (2, 3))

    def test_get_refreshes_recency(self):
        c = LRUCache(2)
        c.put("a", 1)
        c.put("b", 2)
        c.get("a")
        c.put("c", 3)
        self.assertEqual((c.get("a"), c.get("b"), c.get("c")), (1, None, 3))

    def test_updating_existing_key_does_not_evict(self):
        c = LRUCache(2)
        c.put("a", 1)
        c.put("b", 2)
        c.put("a", 10)
        self.assertEqual(len(c), 2)
        c.put("d", 4)
        self.assertEqual((c.get("a"), c.get("b"), c.get("d")), (10, None, 4))

    def test_capacity_one_and_falsy_values(self):
        c = LRUCache(1)
        c.put("a", 0)
        self.assertEqual(c.get("a", "miss"), 0)
        c.put("b", None)
        self.assertEqual(c.get("a", "miss"), "miss")
        self.assertIsNone(c.get("b", "miss"))

    def test_capacity_must_be_positive(self):
        with self.assertRaises(ValueError):
            LRUCache(0)

    def test_matches_a_simple_model_on_random_operations(self):
        rng = random.Random(7)
        c, model = LRUCache(4), []  # model: [key, value], oldest first
        for i in range(3000):
            key = rng.randrange(8)
            found = next((p for p in model if p[0] == key), None)
            if found:
                model.remove(found)
            if rng.random() < 0.5:
                self.assertEqual(c.get(key, "miss"), found[1] if found else "miss")
                if found:
                    model.append(found)
            else:
                c.put(key, i)
                model.append([key, i])
                del model[:-4]
            self.assertEqual(len(c), len(model))

    def test_operations_do_not_slow_down_with_capacity(self):
        n = 100000
        c = LRUCache(n)
        start = time.perf_counter()
        for i in range(n):
            c.put(i, i)
        for i in range(n - 1, n - 20001, -1):
            c.get(i // 2)
            c.put(n + i, i)
        self.assertLess(time.perf_counter() - start, 2.0)

    def test_does_not_use_ready_made_lru(self):
        banned = {"OrderedDict", "lru_cache", "popitem", "iter"}  # iter/popitem: leaning on dict order
        used = set()
        for node in ast.walk(ast.parse(inspect.getsource(solution))):
            if isinstance(node, ast.Name):
                used.add(node.id)
            elif isinstance(node, ast.Attribute):
                used.add(node.attr)
            elif isinstance(node, ast.alias):
                used.add(node.name)
                banned.add("cache")  # "from functools import cache"
        self.assertEqual(used & banned, set())


if __name__ == "__main__":
    unittest.main()
