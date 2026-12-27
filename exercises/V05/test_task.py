import time
import unittest

from solution import longest_unique_substring, pair_with_sum


class PairWithSumTest(unittest.TestCase):
    def test_finds_indices(self):
        self.assertEqual(pair_with_sum([2, 7, 11, 15], 9), (0, 1))

    def test_no_pair_returns_none(self):
        self.assertIsNone(pair_with_sum([1, 2, 3], 100))
        self.assertIsNone(pair_with_sum([], 0))

    def test_one_ement_is_not_used_twice(self):
        self.assertIsNone(pair_with_sum([5], 10))
        self.assertIsNone(pair_with_sum([5, 1], 10))

    def test_duplicate_values_and_negatives(self):
        self.assertEqual(pair_with_sum([3, 3], 6), (0, 1))
        self.assertEqual(pair_with_sum([-3, 4, 3, 90], 0), (0, 2))

    def test_tie_break_smalst_j_then_smallest_i(self):
        self.assertEqual(pair_with_sum([1, 1, 4, 0, 5], 5), (0, 2))
        self.assertEqual(pair_with_sum([0, 9, 5, 5, 0], 5), (0, 2))

    def test_input_is_not_modified(self):
        nums = [4, 1, 3]
        pair_with_sum(nums, 7)
        self.assertEqual(nums, [4, 1, 3])

    def test_large_input_finishes_quickly(self):
        nums = list(range(40000))
        start = time.perf_counter()
        self.assertIsNone(pair_with_sum(nums, -1))
        self.assertLess(time.perf_counter() - start, 0.8)


class LongestUniqueSubstringTest(unittest.TestCase):
    def test_examps(self):
        self.assertEqual(longest_unique_substring("abcabcbb"), 3)
        self.assertEqual(longest_unique_substring("bbbbb"), 1)
        self.assertEqual(longest_unique_substring("pwwkew"), 3)

    def test_empty_and_sing(self):
        self.assertEqual(longest_unique_substring(""), 0)
        self.assertEqual(longest_unique_substring(" "), 1)

    def test_repeat_that_lies_before_the_window(self):
        self.assertEqual(longest_unique_substring("abba"), 2)
        self.assertEqual(longest_unique_substring("tmmzuxt"), 5)

    def test_non_ascii(self):
        self.assertEqual(longest_unique_substring("中文中国"), 3)

    def test_large_input_finishes_quickly(self):
        s = "".join(chr(0x4E00 + i) for i in range(100000))
        start = time.perf_counter()
        self.assertEqual(longest_unique_substring(s), 100000)
        self.assertLess(time.perf_counter() - start, 0.8)


if __name__ == "__main__":
    unittest.main()
