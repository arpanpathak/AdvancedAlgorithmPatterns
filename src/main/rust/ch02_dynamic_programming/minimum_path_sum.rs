impl Solution {
    /// @param grid weighted grid
    /// @return     min path sum
    pub fn min_path_sum(grid: Vec<Vec<i32>>) -> i32 {
        let (m, n) = (grid.len(), grid[0].len());
        let mut dp = vec![0; n];

        for i in 0..m {
            for j in 0..n {
                dp[j] = if i == 0 && j == 0 { grid[0][0] }
                    else if i == 0 { dp[j - 1] + grid[i][j] }
                    else if j == 0 { dp[j] + grid[i][j] }
                    else { dp[j].min(dp[j - 1]) + grid[i][j] };
            }
        }
        dp[n - 1]
    }
}
