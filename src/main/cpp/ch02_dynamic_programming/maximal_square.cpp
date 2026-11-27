#include <vector>

class MaximalSquare {
public:
    /**
     * @param matrix binary matrix of '0'/'1'
     * @return       area of the largest all-1 square
     */
    int maximalSquare(std::vector<std::vector<char>>& matrix) {
        int m = matrix.size(), n = matrix[0].size();
        std::vector<std::vector<int>> dp(m, std::vector<int>(n, 0));
        int maxSize = 0;

        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++) {
                if (matrix[i][j] == '1') {
                    if (i == 0 || j == 0) dp[i][j] = 1;                       // boundary
                    else dp[i][j] = std::min({dp[i-1][j], dp[i][j-1], dp[i-1][j-1]}) + 1;
                    maxSize = std::max(maxSize, dp[i][j]);
                }
            }
        }

        return maxSize * maxSize;                        // area
    }
};
