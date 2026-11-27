#include <vector>

class BestTimeToBuyAndSellStockII {
public:
    /**
     * @param prices daily prices
     * @return      maximum profit with unlimited transactions
     */
    int maxProfit(std::vector<int>& prices) {
        int profit = 0;

        for (int i = 1; i < (int)prices.size(); i++) {
            if (prices[i] > prices[i - 1]) {
                profit += prices[i] - prices[i - 1];     // bank every up-step
            }
        }

        return profit;
    }
};
