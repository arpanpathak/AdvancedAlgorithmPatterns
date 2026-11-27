public class UnboundedKnapsack {
    /**
     * @param weights  the weight of each item
     * @param values   the value of each item
     * @param capacity the total weight the knapsack can carry
     * @return         the maximum total value achievable with total weight <= capacity
     */
    public int unboundedKnapsack(int[] weights, int[] values, int capacity) {
        int[] dp = new int[capacity + 1];

        for (int i = 0; i < weights.length; i++) {
            for (int c = weights[i]; c <= capacity; c++) {   // ascending = unbounded semantics
                dp[c] = Math.max(dp[c], dp[c - weights[i]] + values[i]);
            }
        }

        return dp[capacity];
    }
}
