from functools import lru_cache

MOD = 1_000_000_007

def count_ways(n: int, k: int, m: int) -> int:
    """
    @param n: number of coins (0..n-1)
    @param k: coins to pick
    @param m: divisor
    @return:  ways to pick k coins with sum divisible by m
    """
    @lru_cache(None)
    def solve(idx: int, left: int, rem: int) -> int:
        if left == 0:
            return 1 if rem == 0 else 0
        if n - idx < left or idx == n:
            return 0                        # not enough coins left — pruning

        skip = solve(idx + 1, left, rem)
        pick = solve(idx + 1, left - 1, (rem + idx) % m)
        return (skip + pick) % MOD

    return solve(0, k, 0)
