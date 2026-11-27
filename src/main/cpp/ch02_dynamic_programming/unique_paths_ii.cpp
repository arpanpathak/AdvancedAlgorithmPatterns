#include <vector>

class UniquePathsII {
public:
    /**
     * @param obstacleGrid 0/1 grid
     * @return             number of paths avoiding obstacles
     */
    int uniquePathsWithObstacles(std::vector<std::vector<int>>& obstacleGrid) {
        int R = obstacleGrid.size(), C = obstacleGrid[0].size();
        if (obstacleGrid[0][0] == 1) return 0;

        std::vector<long> dp(C, 0);
        dp[0] = 1;

        for (int r = 0; r < R; r++) {
            for (int c = 0; c < C; c++) {
                if (obstacleGrid[r][c] == 1) dp[c] = 0;
                else if (c > 0) dp[c] += dp[c - 1];
            }
        }

        return (int)dp[C - 1];
    }
};
