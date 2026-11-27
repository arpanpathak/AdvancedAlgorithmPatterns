#include <vector>

class UniquePaths {
public:
    /**
     * @param m rows
     * @param n cols
     * @return  number of right/down paths
     */
    int uniquePaths(int m, int n) {
        std::vector<int> dp(n, 1);

        for (int r = 1; r < m; r++) {
            for (int c = 1; c < n; c++) {
                dp[c] += dp[c - 1];
            }
        }

        return dp[n - 1];
    }
};
