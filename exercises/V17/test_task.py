import math
import random
import unittest

from solution import causal_attention, softmax


def rand(rows, cols, seed):
    rng = random.Random(seed)
    return [[rng.uniform(-1, 1) for _ in range(cols)] for _ in range(rows)]


class SoftmaxTest(unittest.TestCase):
    def test_known_values(self):
        out = softmax([0.0, math.log(3)])
        self.assertAlmostEqual(out[0], 0.25)
        self.assertAlmostEqual(out[1], 0.75)

    def test_large_values_do_not_overflow(self):
        out = softmax([1000.0, 1000.0])
        self.assertAlmostEqual(out[0], 0.5)

    def test_very_negative_values(self):
        out = softmax([-1000.0, -1000.0, -1000.0])
        self.assertAlmostEqual(sum(out), 1.0)


class CausalAttentionTest(unittest.TestCase):
    def setUp(self):
        self.Q, self.K, self.V = rand(5, 4, 1), rand(5, 4, 2), rand(5, 3, 3)

    def test_output_and_weight_shapes(self):
        out, w = causal_attention(self.Q, self.K, self.V)
        self.assertEqual((len(out), len(out[0])), (5, 3))
        self.assertEqual((len(w), len(w[0])), (5, 5))

    def test_rows_of_weights_sum_to_one_and_future_is_zero(self):
        _, w = causal_attention(self.Q, self.K, self.V)
        for i, row in enumerate(w):
            self.assertAlmostEqual(sum(row), 1.0)
            self.assertEqual(row[i + 1:], [0.0] * (4 - i))

    def test_first_position_only_sees_itself(self):
        out, _ = causal_attention(self.Q, self.K, self.V)
        for a, b in zip(out[0], self.V[0]):
            self.assertAlmostEqual(a, b)

    def test_changing_the_future_does_not_change_the_past(self):
        before, _ = causal_attention(self.Q, self.K, self.V)
        after, _ = causal_attention(self.Q[:-1] + rand(1, 4, 9), self.K[:-1] + rand(1, 4, 10),
                                    self.V[:-1] + rand(1, 3, 11))
        self.assertEqual(before[:-1], after[:-1])
        self.assertNotEqual(before[-1], after[-1])

    def test_scores_are_scaled_by_sqrt_of_key_dimension(self):
        Q = [[5.0, 0.0, 0.0, 0.0], [2 * math.log(3), 0.0, 0.0, 0.0]]  # Q[0] matters only if Q and K are swapped
        K = [[0.0] * 4, [1.0, 0.0, 0.0, 0.0]]
        V = [[4.0], [8.0]]
        out, w = causal_attention(Q, K, V)
        self.assertAlmostEqual(w[1][0], 0.25)
        self.assertAlmostEqual(w[1][1], 0.75)
        self.assertAlmostEqual(out[1][0], 7.0)

    def test_inputs_are_not_modified(self):
        copy = [row[:] for row in self.V]
        causal_attention(self.Q, self.K, self.V)
        self.assertEqual(self.V, copy)

    def test_mismatched_lengths_raise(self):
        with self.assertRaises(ValueError):
            causal_attention(self.Q, self.K[:-1], self.V)


if __name__ == "__main__":
    unittest.main()
