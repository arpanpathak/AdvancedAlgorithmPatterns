impl Solution {
    /// @param s1 the first string
    /// @param s2 the second string
    /// @return   the length of the longest contiguous substring common to both
    pub fn longest_common_substring(s1: String, s2: String) -> i32 {
        let (b1, b2) = (s1.as_bytes(), s2.as_bytes());
        let (m, n) = (b1.len(), b2.len());
        let mut dp = vec![vec![0i32; n + 1]; m + 1];
        let mut max_len = 0;

        for i in 1..=m {
            for j in 1..=n {
                if b1[i - 1] == b2[j - 1] {
                    dp[i][j] = dp[i - 1][j - 1] + 1;
                    max_len = max_len.max(dp[i][j]);
                }
            }
        }

        max_len
    }
}
