"""V17: causal scaled dot-product attention with plain lists. Only the math module."""


def softmax(xs):
    """Probabilities for a non-empty list of floats. Must not overflow for large values."""
    raise NotImplementedError


def causal_attention(Q, K, V):
    """One attention head with a causal mask.

    Q and K are T x d_k, V is T x d_v (lists of rows).
    Position i may only look at positions 0..i.
    Return (output, weights): output is T x d_v, weights is T x T.
    Raise ValueError if Q, K and V do not have the same number of rows.
    """
    raise NotImplementedError
