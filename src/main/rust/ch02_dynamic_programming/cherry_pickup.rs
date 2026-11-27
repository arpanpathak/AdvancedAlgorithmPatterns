impl Solution {
    /// @param grid cherry grid (1 cherry, 0 empty, -1 blocked)
    /// @return     max cherries collected on the round trip
    pub fn cherry_pickup(grid: Vec<Vec<i32>>) -> i32 {
        let n = grid.len();
        let mut memo = vec![vec![vec![i32::MIN; n]; n]; n];

        fn dfs(grid: &Vec<Vec<i32>>, n: usize, memo: &mut Vec<Vec<Vec<i32>>>,
               row: usize, c1: usize, c2: usize) -> i32 {
            let row2 = row + c1 - c2;
            if row >= n || c1 >= n || row2 >= n || c2 >= n { return i32::MIN; }
            if grid[row][c1] == -1 || grid[row2][c2] == -1 { return i32::MIN; }
            if memo[row][c1][c2] != i32::MIN { return memo[row][c1][c2]; }
            if row == n - 1 && c1 == n - 1 && c2 == n - 1 { return grid[n - 1][n - 1]; }

            let mut cherries = grid[row][c1] + if c1 == c2 { 0 } else { grid[row2][c2] };
            cherries += dfs(grid, n, memo, row + 1, c1, c2)
                .max(dfs(grid, n, memo, row + 1, c1, c2 + 1))
                .max(dfs(grid, n, memo, row + 1, c1 + 1, c2))
                .max(dfs(grid, n, memo, row + 1, c1 + 1, c2 + 1));
            memo[row][c1][c2] = cherries;
            cherries
        }

        dfs(&grid, n, &mut memo, 0, 0, 0).max(0)
    }
}
