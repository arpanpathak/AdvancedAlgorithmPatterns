impl Solution {
    /// @param gain altitude changes
    /// @return     highest altitude reached
    pub fn largest_altitude(gain: Vec<i32>) -> i32 {
        let (mut current, mut highest) = (0, 0);

        for g in gain {
            current += g;
            highest = highest.max(current);
        }

        highest
    }
}
