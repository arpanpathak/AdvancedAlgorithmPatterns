def unique_paths_with_obstacles(obstacle_grid: list[list[int]]) -> int:
    """
    @param obstacle_grid: 0/1 grid
    @return:              number of paths avoiding obstacles
    """
    if obstacle_grid[0][0] == 1:
        return 0

    R, C = len(obstacle_grid), len(obstacle_grid[0])
    dp = [0] * C
    dp[0] = 1

    for r in range(R):
        for c in range(C):
            if obstacle_grid[r][c] == 1:
                dp[c] = 0
            elif c > 0:
                dp[c] += dp[c - 1]

    return dp[-1]
