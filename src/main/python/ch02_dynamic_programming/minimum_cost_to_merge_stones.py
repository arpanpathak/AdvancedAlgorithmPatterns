def merge_stones(stones: list[int], k: int) -> int:
    """
    @param stones: the number of stones in each pile (in order)
    @param k:      exactly k consecutive piles must be merged at each step
    @return:       the minimum total merge cost, or -1 if impossible
    """
    n = len(stones)
    if (n - 1) % (k - 1) != 0:
        return -1                                  # parity check

    prefix = [0] * (n + 1)

    for i, s in enumerate(stones):
        prefix[i + 1] = prefix[i] + s

    from functools import lru_cache

    @lru_cache(None)
    def solve(i: int, j: int, m: int) -> int:
        """
        @param i: start index of the range
        @param j: end index of the range (inclusive)
        @param m: target pile count for this range
        @return:  min cost to reduce stones[i..j] to m piles
        """
        if i == j:
            return 0 if m == 1 else float("inf")
        if m == 1:                                 # first make k piles, then one final merge
            sub = solve(i, j, k)
            return sub + (prefix[j + 1] - prefix[i]) if sub != float("inf") else float("inf")
        best = float("inf")

        for p in range(i, j, k - 1):               # step by k-1: [i,p] must collapse to 1 pile
            left, right = solve(i, p, 1), solve(p + 1, j, m - 1)
            if left != float("inf") and right != float("inf"):
                best = min(best, left + right)

        return best

    return solve(0, n - 1, 1)
