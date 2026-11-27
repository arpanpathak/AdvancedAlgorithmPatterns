#include <vector>
#include <algorithm>

class BestTimeToBuyAndSellStockIII {
public:
    /**
     * @param prices daily prices
     * @return      max profit with at most two transactions
     */
    int maxProfit(std::vector<int>& prices) {
        int n = prices.size();
        if (n < 2) return 0;

        std::vector<int> left(n), right(n);
        int min = prices[0];

        for (int i = 1; i < n; i++) {
            min = std::min(min, prices[i]);
            left[i] = std::max(left[i - 1], prices[i] - min);
        }

        int max = prices[n - 1];

        for (int i = n - 2; i >= 0; i--) {
            max = std::max(max, prices[i]);
            right[i] = std::max(right[i + 1], max - prices[i]);
        }

        int best = 0;

        for (int i = 0; i < n; i++) best = std::max(best, left[i] + right[i]);
        return best;
    }
};
