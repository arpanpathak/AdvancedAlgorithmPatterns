import java.util.*;

public class BestTimeToBuyAndSellStockWithCooldown {
    private Map<Integer, Integer> memo = new HashMap<>();

    private int solve(int[] prices, int buyAt) {
        if (buyAt >= prices.length) return 0;
        if (memo.containsKey(buyAt)) return memo.get(buyAt);

        int best = 0;

        for (int sellAt = buyAt + 1; sellAt < prices.length; sellAt++) {
            best = Math.max(best, prices[sellAt] - prices[buyAt] + solve(prices, sellAt + 2));
        }
        memo.put(buyAt, best);
        return best;
    }

    /**
     * @param prices daily prices
     * @return      max profit with one-day cooldown
     */
    public int maxProfit(int[] prices) {
        return solve(prices, 0);
    }
}
