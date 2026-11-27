impl Solution {
    /// @param X first string
    /// @param Y second string
    /// @return  shortest common supersequence
    pub fn shortest_common_supersequence(X: String, Y: String) -> String {
        let (xb, yb) = (X.as_bytes(), Y.as_bytes());
        let (m, n) = (xb.len(), yb.len());
        let mut dp = vec![vec![0; n + 1]; m + 1];

        for i in 1..=m {
            for j in 1..=n {
                dp[i][j] = if xb[i - 1] == yb[j - 1] { dp[i - 1][j - 1] + 1 }
                           else { dp[i - 1][j].max(dp[i][j - 1]) };
            }
        }

        let mut scs: Vec<u8> = Vec::new();
        let (mut i, mut j) = (m, n);

        while i > 0 && j > 0 {
            if xb[i - 1] == yb[j - 1] { scs.push(xb[i - 1]); i -= 1; j -= 1; }
            else if dp[i - 1][j] > dp[i][j - 1] { scs.push(xb[i - 1]); i -= 1; }
            else { scs.push(yb[j - 1]); j -= 1; }
        }

        while i > 0 { scs.push(xb[i - 1]); i -= 1; }
        while j > 0 { scs.push(yb[j - 1]); j -= 1; }

        scs.reverse();
        String::from_utf8(scs).unwrap()
    }
}
