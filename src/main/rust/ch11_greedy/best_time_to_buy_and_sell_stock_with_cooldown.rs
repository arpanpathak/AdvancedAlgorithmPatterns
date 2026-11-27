use std::collections::HashMap;

impl Solution {
    /// @param prices daily prices
    /// @return      max profit with one-day cooldown
    pub fn max_profit(prices: Vec<i32>) -> i32 {
        fn solve(prices: &[i32], buy_at: usize, memo: &mut HashMap<usize, i32>) -> i32 {
            if buy_at >= prices.len() {
                return 0;
            }
            if let Some(&v) = memo.get(&buy_at) {
                return v;
            }

            let best = ((buy_at + 1)..prices.len())
                .map(|sell| prices[sell] - prices[buy_at] + solve(prices, sell + 2, memo))
                .fold(0, i32::max);
            memo.insert(buy_at, best);
            best
        }

        solve(&prices, 0, &mut HashMap::new())
    }
}
