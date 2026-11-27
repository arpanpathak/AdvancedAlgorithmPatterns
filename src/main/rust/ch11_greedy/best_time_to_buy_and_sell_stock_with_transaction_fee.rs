impl Solution {
    /// @param prices daily prices
    /// @param fee    per-transaction fee
    /// @return       max profit
    pub fn max_profit(prices: Vec<i32>, fee: i32) -> i32 {
        let Some(&first) = prices.first() else {
            return 0;
        };

        let (mut hold, mut cash) = (-first, 0);

        for &price in &prices[1..] {
            cash = cash.max(hold + price - fee);   // sell
            hold = hold.max(cash - price);         // buy
        }

        cash
    }
}
