impl Solution {
    /// @param weights  the weight of each item
    /// @param values   the value of each item
    /// @param capacity the total weight the knapsack can carry
    /// @return         the maximum total value achievable with total weight <= capacity
    pub fn unbounded_knapsack(weights: Vec<i32>, values: Vec<i32>, capacity: i32) -> i32 {
        let cap = capacity as usize;
        let mut dp = vec![0i32; cap + 1];

        for (&w, &v) in weights.iter().zip(&values) {
            let w = w as usize;

            for c in w..=cap { // ascending = unbounded semantics
                dp[c] = dp[c].max(dp[c - w] + v);
            }
        }
        dp[cap]
    }
}
