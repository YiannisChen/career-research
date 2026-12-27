def pair_with_sum(nums, target):
    first = {}
    for j, x in enumerate(nums):
        if target - x in first:
            return first[target - x], j
        first.setdefault(x, j)
    return None


def longest_unique_substring(s):
    last, left, best = {}, 0, 0
    for right, ch in enumerate(s):
        if ch in last and last[ch] >= left:
            left = last[ch] + 1
        last[ch] = right
        best = max(best, right - left + 1)
    return best
