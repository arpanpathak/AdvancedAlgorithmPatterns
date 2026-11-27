public class BestTimeToBuyAndSellStockII {
    /**
     * @param prices daily prices
     * @return      maximum profit with unlimited transactions
     */
    public int maxProfit(int[] prices) {
        int profit = 0;

        for (int i = 1; i < prices.length; i++) {
            if (prices[i] > prices[i - 1]) {
                profit += prices[i] - prices[i - 1];     // bank every up-step
            }
        }

        return profit;
    }
}
