import time
import unittest

from solution import count_subarrays_with_sum, is_valid_brackets


class BracketsTest(unittest.TestCase):
    def test_valid(self):
        for s in ("", "()", "()[]{}", "{[()]}"):
            self.assertIs(is_valid_brackets(s), True, s)

    def test_wrong_kind_or_order(self):
        for s in ("(]", "([)]", ")("):
            self.assertIs(is_valid_brackets(s), False, s)

    def test_unclosed_or_unopened(self):
        for s in ("(", "]", "(()", "())"):
            self.assertIs(is_valid_brackets(s), False, s)


class SubarraySumTest(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(count_subarrays_with_sum([1, 1, 1], 2), 2)
        self.assertEqual(count_subarrays_with_sum([1, 2, 3], 3), 2)

    def test_empty(self):
        self.assertEqual(count_subarrays_with_sum([], 0), 0)

    def test_negative_numbers(self):
        self.assertEqual(count_subarrays_with_sum([1, -1, 0], 0), 3)
        self.assertEqual(count_subarrays_with_sum([3, 4, -7, 1, 3, 3, 1, -4], 7), 4)

    def test_prefix_starting_at_index_zero_counts(self):
        self.assertEqual(count_subarrays_with_sum([5], 5), 1)

    def test_all_zeros(self):
        self.assertEqual(count_subarrays_with_sum([0] * 100, 0), 5050)

    def test_large_input_finishes_quickly(self):
        nums = [1, -1] * 10000
        start = time.perf_counter()
        self.assertEqual(count_subarrays_with_sum(nums, 2), 0)
        self.assertLess(time.perf_counter() - start, 1.5)


if __name__ == "__main__":
    unittest.main()
