impl Solution {
    /// @param grid 0/1 grid
    /// @return     max island area
    pub fn max_area_of_island(mut grid: Vec<Vec<i32>>) -> i32 {
        let (rows, cols) = (grid.len(), grid[0].len());
        let mut best = 0;

        fn dfs(grid: &mut Vec<Vec<i32>>, r: i32, c: i32, rows: i32, cols: i32) -> i32 {
            if r < 0 || c < 0 || r >= rows || c >= cols || grid[r as usize][c as usize] == 0 {
                return 0;
            }
            grid[r as usize][c as usize] = 0;        // sink: visited
            1 + dfs(grid, r + 1, c, rows, cols) + dfs(grid, r - 1, c, rows, cols)
              + dfs(grid, r, c + 1, rows, cols) + dfs(grid, r, c - 1, rows, cols)
        }

        for r in 0..rows {
            for c in 0..cols {
                if grid[r][c] == 1 {
                    best = best.max(dfs(&mut grid, r as i32, c as i32, rows as i32, cols as i32));
                }
            }
        }

        best
    }
}
