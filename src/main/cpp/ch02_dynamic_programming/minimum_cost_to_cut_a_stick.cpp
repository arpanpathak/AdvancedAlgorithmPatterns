#include <vector>
#include <algorithm>
#include <climits>

class MinimumCostToCutAStick {
    std::vector<int> points;
    std::vector<std::vector<int>> memo;

public:
    /**
     * @param n    the length of the stick
     * @param cuts the positions where cuts must be made (any order)
     * @return     the minimum total cost to make all cuts
     */
    int minCost(int n, std::vector<int> cuts) {
        std::sort(cuts.begin(), cuts.end());
        points = {0};
        points.insert(points.end(), cuts.begin(), cuts.end());
        points.push_back(n);

        int m = (int)points.size();
        memo.assign(m, std::vector<int>(m, -1));
        return solve(0, m - 1);
    }

private:
    /**
     * @param left  index of the left boundary cut-point
     * @param right index of the right boundary cut-point
     * @return      minimum cost to fully cut the segment (points[left], points[right])
     */
    int solve(int left, int right) {
        if (memo[left][right] != -1) return memo[left][right];
        if (left + 1 >= right) return 0;
        int best = INT_MAX;

        for (int k = left + 1; k < right; k++) {
            best = std::min(best,
                (points[right] - points[left]) + solve(left, k) + solve(k, right));
        }

        return memo[left][right] = best;
    }
};
