import math


def softmax(xs):
    top = max(xs)
    exps = [math.exp(x - top) for x in xs]
    total = sum(exps)
    return [e / total for e in exps]


def causal_attention(Q, K, V):
    if not (len(Q) == len(K) == len(V)):
        raise ValueError("Q, K, V need the same number of rows")
    T = len(Q)
    output, weights = [], []
    for i, q in enumerate(Q):
        scale = math.sqrt(len(q))
        seen = softmax([sum(a * b for a, b in zip(q, K[j])) / scale for j in range(i + 1)])
        weights.append(seen + [0.0] * (T - i - 1))
        output.append([sum(w * V[j][c] for j, w in enumerate(seen)) for c in range(len(V[0]))])
    return output, weights
