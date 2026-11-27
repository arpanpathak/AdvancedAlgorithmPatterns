public class BestTimeToBuyAndSellStockWithTransactionFee {
    /**
     * @param prices daily prices
     * @param fee    per-transaction fee
     * @return       max profit
     */
    public int maxProfit(int[] prices, int fee) {
        int hold = -prices[0], cash = 0;

        for (int i = 1; i < prices.length; i++) {
            cash = Math.max(cash, hold + prices[i] - fee);   // sell
            hold = Math.max(hold, cash - prices[i]);         // buy
        }

        return cash;
    }
}
