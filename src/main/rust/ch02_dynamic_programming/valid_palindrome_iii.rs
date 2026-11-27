impl Solution {
    /// @param s input string
    /// @param k max deletions
    /// @return  true iff k deletions can make it a palindrome
    pub fn is_valid_palindrome(s: String, k: i32) -> bool {
        let chars: Vec<char> = s.chars().collect();
        let n = chars.len();
        let mut dp = vec![vec![0; n]; n];

        for length in 1..=n {
            for i in 0..=(n - length) {
                let j = i + length - 1;
                dp[i][j] = if length == 1 {
                    1
                } else if chars[i] == chars[j] {
                    2 + dp[i + 1][j - 1]
                } else {
                    dp[i + 1][j].max(dp[i][j - 1])
                };
            }
        }
        dp[0][n - 1] >= n as i32 - k
    }
}
