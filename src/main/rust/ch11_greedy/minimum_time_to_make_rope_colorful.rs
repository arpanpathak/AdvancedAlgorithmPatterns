impl Solution {
    /// @param colors      balloon colors
    /// @param needed_time removal times
    /// @return            min total removal time
    pub fn min_cost(colors: String, mut needed_time: Vec<i32>) -> i32 {
        let bytes = colors.as_bytes();
        let mut total = 0;

        for i in 1..needed_time.len() {
            if bytes[i] == bytes[i - 1] {
                total += needed_time[i].min(needed_time[i - 1]);
                needed_time[i] = needed_time[i].max(needed_time[i - 1]);
            }
        }

        total
    }
}
