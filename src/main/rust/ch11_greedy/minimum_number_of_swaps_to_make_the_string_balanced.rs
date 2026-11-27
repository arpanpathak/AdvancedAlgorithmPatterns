impl Solution {
    /// @param s bracket string
    /// @return  min swaps
    pub fn min_swaps(s: String) -> i32 {
        let (mut imbalance, mut max_imbalance) = (0, 0);

        for b in s.bytes() {
            imbalance += if b == b']' { 1 } else { -1 };
            max_imbalance = max_imbalance.max(imbalance);
        }
        (max_imbalance + 1) / 2
    }
}
