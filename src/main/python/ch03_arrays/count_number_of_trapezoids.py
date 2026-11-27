from collections import Counter

def count_trapezoids(points: list[list[int]]) -> int:
    mod = 1_000_000_007
    y_counts = Counter(y for _, y in points)

    result = 0
    prefix_sum = 0

    for count in y_counts.values():
        if count >= 2:
            comb = (count * (count - 1) // 2) % mod
            result = (result + prefix_sum * comb) % mod
            prefix_sum = (prefix_sum + comb) % mod

    return result
