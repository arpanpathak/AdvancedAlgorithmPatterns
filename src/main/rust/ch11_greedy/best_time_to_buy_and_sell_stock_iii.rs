impl Solution {
    /// @param prices daily prices
    /// @return      max profit with at most two transactions
    pub fn max_profit(prices: Vec<i32>) -> i32 {
        let n = prices.len();
        if n < 2 {
            return 0;
        }

        let mut left = vec![0; n];
        let mut min_price = prices[0];

        for i in 1..n {
            min_price = min_price.min(prices[i]);
            left[i] = left[i - 1].max(prices[i] - min_price);
        }

        let mut right = vec![0; n];
        let mut max_price = prices[n - 1];

        for i in (0..n - 1).rev() {
            max_price = max_price.max(prices[i]);
            right[i] = right[i + 1].max(max_price - prices[i]);
        }

        left.iter().zip(&right).map(|(l, r)| l + r).max().unwrap_or(0)
    }
}
