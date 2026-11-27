impl Solution {
    /// @param k the number of eggs available
    /// @param n the number of floors in the building
    /// @return  the minimum number of drops (worst case) to determine the critical floor
    pub fn super_egg_drop(k: i32, n: i32) -> i32 {
        let (k, n) = (k as usize, n as usize);
        let mut dp = vec![0usize; k + 1];
        let mut moves = 0;

        while dp[k] < n {
            moves += 1;

            for eggs in (1..=k).rev() {
                dp[eggs] += dp[eggs - 1] + 1;
            }
        }

        moves
    }
}
