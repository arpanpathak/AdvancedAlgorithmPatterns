impl Solution {
    /// @param grid 0/1 grid
    /// @return     island perimeter
    pub fn island_perimeter(grid: Vec<Vec<i32>>) -> i32 {
        let (m, n) = (grid.len(), grid[0].len());
        let mut perimeter = 0;

        for r in 0..m {
            for c in 0..n {
                if grid[r][c] == 1 {
                    perimeter += (r == 0 || grid[r - 1][c] == 0) as i32;
                    perimeter += (r == m - 1 || grid[r + 1][c] == 0) as i32;
                    perimeter += (c == 0 || grid[r][c - 1] == 0) as i32;
                    perimeter += (c == n - 1 || grid[r][c + 1] == 0) as i32;
                }
            }
        }

        perimeter
    }
}
