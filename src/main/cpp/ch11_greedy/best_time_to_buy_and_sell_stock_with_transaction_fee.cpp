#include <vector>
#include <algorithm>

class BestTimeToBuyAndSellStockWithTransactionFee {
public:
    /**
     * @param prices daily prices
     * @param fee    per-transaction fee
     * @return       max profit
     */
    int maxProfit(std::vector<int>& prices, int fee) {
        int hold = -prices[0], cash = 0;

        for (int i = 1; i < (int)prices.size(); i++) {
            cash = std::max(cash, hold + prices[i] - fee);   // sell
            hold = std::max(hold, cash - prices[i]);         // buy
        }

        return cash;
    }
};
