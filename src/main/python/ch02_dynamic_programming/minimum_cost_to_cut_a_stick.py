def min_cost(n: int, cuts: list[int]) -> int:
    """
    @param n:    the length of the stick
    @param cuts: the positions where cuts must be made (any order)
    @return:     the minimum total cost to make all cuts
    """
    points = [0] + sorted(cuts) + [n]
    m = len(points)
    from functools import lru_cache

    @lru_cache(None)
    def solve(left: int, right: int) -> int:
        """
        @param left:  index of the left boundary cut-point
        @param right: index of the right boundary cut-point
        @return:      minimum cost to fully cut the segment (points[left], points[right])
        """
        if left + 1 >= right:
            return 0                                   # no cuts inside: free

        return min(
            (points[right] - points[left]) + solve(left, k) + solve(k, right)

            for k in range(left + 1, right)
        )

    return solve(0, m - 1)
