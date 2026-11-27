#include <vector>
#include <algorithm>

class StoneGame {
    int solve(std::vector<int>& piles, int i, int j, std::vector<std::vector<int>>& memo) {
        if (i > j) return 0;
        if (memo[i][j]) return memo[i][j];

        return memo[i][j] = std::max(
            piles[i] - solve(piles, i + 1, j, memo),
            piles[j] - solve(piles, i, j - 1, memo));
    }

public:
    /**
     * @param piles stone piles
     * @return     true iff the first player can win
     */
    bool stoneGame(std::vector<int>& piles) {
        std::vector<std::vector<int>> memo(piles.size(), std::vector<int>(piles.size(), 0));
        return solve(piles, 0, piles.size() - 1, memo) > 0;
    }
};
