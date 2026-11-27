#include <vector>
#include <unordered_map>

class BestTimeToBuyAndSellStockWithCooldown {
    std::unordered_map<int, int> memo;

    int solve(std::vector<int>& prices, int buyAt) {
        if (buyAt >= (int)prices.size()) return 0;
        if (memo.count(buyAt)) return memo[buyAt];

        int best = 0;

        for (int sellAt = buyAt + 1; sellAt < (int)prices.size(); sellAt++) {
            best = std::max(best, prices[sellAt] - prices[buyAt] + solve(prices, sellAt + 2));
        }

        return memo[buyAt] = best;
    }

public:
    /**
     * @param prices daily prices
     * @return      max profit with one-day cooldown
     */
    int maxProfit(std::vector<int>& prices) {
        return solve(prices, 0);
    }
};
