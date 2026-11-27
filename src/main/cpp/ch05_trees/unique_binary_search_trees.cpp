#include <vector>

class UniqueBinarySearchTrees {
public:
    /**
     * @param n node count
     * @return  number of BSTs
     */
    int numTrees(int n) {
        std::vector<long> dp(n + 1, 0);
        dp[0] = dp[1] = 1;

        for (int nodes = 2; nodes <= n; nodes++) {
            for (int root = 1; root <= nodes; root++) {
                dp[nodes] += dp[root - 1] * dp[nodes - root];
            }
        }

        return static_cast<int>(dp[n]);
    }
};
