from functools import lru_cache

def min_number_of_semesters(n: int, dependencies: list[list[int]], k: int) -> int:
    """
    @param n:            course count
    @param dependencies: prerequisite pairs
    @param k:            semester cap
    @return:             min semesters
    """
    prereqs = [0] * n

    for pre, course in dependencies:
        prereqs[course - 1] |= 1 << (pre - 1)

    all_finished = (1 << n) - 1

    @lru_cache(None)
    def solve(finished: int) -> int:
        if finished == all_finished:
            return 0

        available = 0

        for i in range(n):
            if (finished & (1 << i)) == 0 and (finished & prereqs[i]) == prereqs[i]:
                available |= 1 << i

        if available.bit_count() <= k:
            return 1 + solve(finished | available)

        best = float("inf")
        sub = available

        while sub:
            if sub.bit_count() <= k:
                best = min(best, 1 + solve(finished | sub))
            sub = (sub - 1) & available

        return best

    return solve(0)
