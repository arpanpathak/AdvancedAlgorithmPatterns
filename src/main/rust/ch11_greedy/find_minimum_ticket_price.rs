impl Solution {
    /// @param departure     departure costs by day
    /// @param return_prices return costs by day
    /// @return              minimum total trip cost
    pub fn find_minimum_ticket_cost(departure: Vec<i32>, return_prices: Vec<i32>) -> i32 {
        let mut min_return = i32::MAX;
        let mut min_cost = i32::MAX;

        for (&dep, &ret) in departure.iter().zip(&return_prices).rev() {
            min_return = min_return.min(ret);
            min_cost = min_cost.min(dep + min_return);
        }

        min_cost
    }
}
