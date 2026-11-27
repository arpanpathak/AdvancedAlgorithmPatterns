#include <vector>
#include <algorithm>

class BurstBalloons {
public:
    /**
     * @param nums balloon values
     * @return     max coins from bursting all balloons
     */
    int maxCoins(std::vector<int>& nums) {
        int n = nums.size();
        std::vector<int> a(n + 2, 1);              // sentinels

        for (int i = 0; i < n; i++) a[i + 1] = nums[i];

        std::vector<std::vector<int>> dp(n + 2, std::vector<int>(n + 2, 0));

        for (int len = 1; len <= n; len++) {
            for (int left = 1; left + len - 1 <= n; left++) {
                int right = left + len - 1;

                for (int k = left; k <= right; k++) {
                    dp[left][right] = std::max(dp[left][right],
                        a[left - 1] * a[k] * a[right + 1] + dp[left][k - 1] + dp[k + 1][right]);
                }
            }
        }

        return dp[1][n];
    }
};
