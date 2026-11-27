#include <string>
#include <vector>
#include <algorithm>

class LongestCommonSubstring {
public:
    /**
     * @param s1 the first string
     * @param s2 the second string
     * @return   the length of the longest contiguous substring common to both
     */
    int longestCommonSubstring(const std::string& s1, const std::string& s2) {
        int m = (int)s1.size(), n = (int)s2.size();
        std::vector<std::vector<int>> dp(m + 1, std::vector<int>(n + 1, 0));
        int maxLen = 0;

        for (int i = 1; i <= m; i++) {
            for (int j = 1; j <= n; j++) {
                if (s1[i - 1] == s2[j - 1]) {
                    dp[i][j] = dp[i - 1][j - 1] + 1;
                    maxLen = std::max(maxLen, dp[i][j]);
                }
            }
        }

        return maxLen;
    }
};
