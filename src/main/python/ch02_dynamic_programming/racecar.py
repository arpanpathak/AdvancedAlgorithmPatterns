from functools import lru_cache

def racecar(target: int) -> int:
    """
    @param target: target position
    @return:       min instructions (A/R) to reach it
    """
    @lru_cache(None)
    def dfs(pos: int, speed: int) -> int:
        if pos == target:
            return 0
        if pos < -10000 or pos > 10000:
            return float("inf")

        reverse_speed = -1 if speed > 0 else 1
        return 1 + min(dfs(pos + speed, speed * 2), dfs(pos, reverse_speed))

    return dfs(0, 1)
