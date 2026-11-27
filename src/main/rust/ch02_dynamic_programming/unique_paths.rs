impl Solution {
    /// @param m rows
    /// @param n cols
    /// @return  number of right/down paths
    pub fn unique_paths(m: i32, n: i32) -> i32 {
        let n = n as usize;
        let mut dp = vec![1i64; n];

        for _ in 1..m {
            for c in 1..n {
                dp[c] += dp[c - 1];
            }
        }
        dp[n - 1] as i32
    }
}
