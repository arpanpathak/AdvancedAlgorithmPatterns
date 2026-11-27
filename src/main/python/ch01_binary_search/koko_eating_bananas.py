def min_eating_speed(piles: list[int], h: int) -> int:
    """O(R) candidate speeds × O(n) check each = O(R·n). Too slow for R up to 1e9."""

    for k in range(1, max(piles) + 1):
        if sum((p + k - 1) // k for p in piles) <= h:
            return k

    return max(piles)
