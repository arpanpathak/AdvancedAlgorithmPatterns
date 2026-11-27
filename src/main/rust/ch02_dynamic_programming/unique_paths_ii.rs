impl Solution {
    /// @param obstacle_grid 0/1 grid
    /// @return              number of paths avoiding obstacles
    pub fn unique_paths_with_obstacles(obstacle_grid: Vec<Vec<i32>>) -> i32 {
        if obstacle_grid[0][0] == 1 {
            return 0;
        }

        let cols = obstacle_grid[0].len();
        let mut dp = vec![0i64; cols];
        dp[0] = 1;

        for row in &obstacle_grid {
            for col in 0..cols {
                if row[col] == 1 {
                    dp[col] = 0;
                } else if col > 0 {
                    dp[col] += dp[col - 1];
                }
            }
        }
        dp[cols - 1] as i32
    }
}
