#include <string>
#include <vector>
#include <algorithm>

class PalindromePartitioningII {
public:
    /**
     * @param s input string
     * @return  minimum palindrome cuts
     */
    int minCut(std::string s) {
        int n = s.size();
        std::vector<std::vector<bool>> pal(n, std::vector<bool>(n, false));
        std::vector<int> cuts(n, 0);

        for (int end = 0; end < n; end++) {
            int best = end;

            for (int start = 0; start <= end; start++) {
                if (s[start] == s[end] && (end - start <= 2 || pal[start + 1][end - 1])) {
                    pal[start][end] = true;
                    best = start == 0 ? 0 : std::min(best, cuts[start - 1] + 1);
                }
            }
            cuts[end] = best;
        }

        return cuts[n - 1];
    }
};
