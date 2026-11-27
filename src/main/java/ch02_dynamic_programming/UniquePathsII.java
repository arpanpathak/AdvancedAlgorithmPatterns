public class UniquePathsII {
    /**
     * @param obstacleGrid 0/1 grid
     * @return             number of paths avoiding obstacles
     */
    public int uniquePathsWithObstacles(int[][] obstacleGrid) {
        int R = obstacleGrid.length, C = obstacleGrid[0].length;
        if (obstacleGrid[0][0] == 1) return 0;

        int[] dp = new int[C];
        dp[0] = 1;

        for (int r = 0; r < R; r++) {
            for (int c = 0; c < C; c++) {
                if (obstacleGrid[r][c] == 1) dp[c] = 0;
                else if (c > 0) dp[c] += dp[c - 1];
            }
        }

        return dp[C - 1];
    }
}
