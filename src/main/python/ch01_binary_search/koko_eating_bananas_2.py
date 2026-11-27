def min_eating_speed(piles: list[int], h: int) -> int:
    """
    @param piles: the number of bananas in each pile
    @param h:     the number of hours the guards are away (h >= len(piles))
    @return:      the minimum integer speed k such that all piles finish within h hours
    """
    left, right = 1, max(piles)          # right = always-feasible speed

    while left < right:
        mid = left + (right - left) // 2
        if can_eat_all(piles, h, mid):
            right = mid                  # feasible -> try slower
        else:
            left = mid + 1               # infeasible -> must go faster

    return left

def can_eat_all(piles: list[int], h: int, k: int) -> bool:
    """
    @param piles: the pile sizes
    @param h:     the hour budget
    @param k:     candidate speed to test
    @return:      True iff sum of ceil(pile / k) over all piles is <= h
    """
    total_hours = sum((pile + k - 1) // k for pile in piles)   # ceiling division
    return total_hours <= h
