#include <string>
#include <vector>
#include <algorithm>

class ShortestCommonSupersequence {
public:
    /**
     * @param X first string
     * @param Y second string
     * @return  shortest common supersequence
     */
    std::string shortestCommonSupersequence(std::string X, std::string Y) {
        int m = X.size(), n = Y.size();
        std::vector<std::vector<int>> dp(m + 1, std::vector<int>(n + 1));

        for (int i = 1; i <= m; i++)
            for (int j = 1; j <= n; j++)
                dp[i][j] = X[i - 1] == Y[j - 1]
                    ? dp[i - 1][j - 1] + 1 : std::max(dp[i - 1][j], dp[i][j - 1]);

        std::string scs;
        int i = m, j = n;

        while (i > 0 && j > 0) {
            if (X[i - 1] == Y[j - 1]) { scs += X[i - 1]; i--; j--; }
            else if (dp[i - 1][j] > dp[i][j - 1]) { scs += X[i - 1]; i--; }
            else { scs += Y[j - 1]; j--; }
        }

        while (i > 0) scs += X[--i];
        while (j > 0) scs += Y[--j];

        std::reverse(scs.begin(), scs.end());
        return scs;
    }
};
