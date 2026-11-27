struct StockSpanner {
    stack: Vec<(i32, i32)>, // (price, span)
}

impl StockSpanner {
    fn new() -> Self {
        Self { stack: Vec::new() }
    }

    /// @param price today's price
    /// @return      consecutive days with price <= today's
    fn next(&mut self, price: i32) -> i32 {
        let mut span = 1;

        while let Some(&(p, s)) = self.stack.last() {
            if p > price {
                break;
            }
            span += s; // absorbed days
            self.stack.pop();
        }
        self.stack.push((price, span));
        span
    }
}
