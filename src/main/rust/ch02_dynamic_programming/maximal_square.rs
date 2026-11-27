impl Solution {
    /// @param matrix binary matrix of '0'/'1'
    /// @return       area of the largest all-1 square
    pub fn maximal_square(matrix: Vec<Vec<char>>) -> i32 {
        let (m, n) = (matrix.len(), matrix[0].len());
        let mut dp = vec![vec![0i32; n]; m];
        let mut max_size = 0;

        for i in 0..m {
            for j in 0..n {
                if matrix[i][j] == '1' {
                    dp[i][j] = if i == 0 || j == 0 { 1 }                     // boundary
                               else { dp[i-1][j].min(dp[i][j-1]).min(dp[i-1][j-1]) + 1 };
                    max_size = max_size.max(dp[i][j]);
                }
            }
        }
        max_size * max_size                          // area
    }
}
