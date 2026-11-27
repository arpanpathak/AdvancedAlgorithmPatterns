#include <vector>
#include <algorithm>
#include <climits>

class MinimumCostToMergeStones {
    std::vector<int> prefix;
    std::vector<std::vector<std::vector<int>>> memo;
    int k;

public:
    /**
     * @param stones the number of stones in each pile (in order)
     * @param k      exactly k consecutive piles must be merged at each step
     * @return       the minimum total merge cost, or -1 if impossible
     */
    int mergeStones(const std::vector<int>& stones, int k) {
        int n = (int)stones.size();
        if ((n - 1) % (k - 1) != 0) return -1;

        prefix.assign(n + 1, 0);

        for (int i = 0; i < n; i++) prefix[i + 1] = prefix[i] + stones[i];
        memo.assign(n, std::vector<std::vector<int>>(n, std::vector<int>(k + 1, -1)));
        this->k = k;
        return solve(0, n - 1, 1);
    }

private:
    int solve(int i, int j, int m) {
        if (memo[i][j][m] != -1) return memo[i][j][m];
        if (i == j) return m == 1 ? 0 : INT_MAX;

        int best = INT_MAX;
        if (m == 1) {
            int sub = solve(i, j, k);
            if (sub != INT_MAX) best = sub + (prefix[j + 1] - prefix[i]);
        } else {
            for (int p = i; p < j; p += k - 1) {
                int left = solve(i, p, 1);
                int right = solve(p + 1, j, m - 1);
                if (left != INT_MAX && right != INT_MAX) best = std::min(best, left + right);
            }
        }

        return memo[i][j][m] = best;
    }
};
