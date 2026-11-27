def max_vacation_days(flights: list[list[int]], days: list[list[int]]) -> int:
    """
    @param flights: adjacency matrix
    @param days:    days[city][week]
    @return:        max vacation days
    """
    cities, weeks = len(flights), len(days[0])
    from functools import lru_cache

    @lru_cache(None)
    def solve(city: int, week: int) -> int:
        if week == weeks:
            return 0

        best = 0

        for nxt in range(cities):
            if city == nxt or flights[city][nxt]:
                best = max(best, days[nxt][week] + solve(nxt, week + 1))

        return best

    return solve(0, 0)
