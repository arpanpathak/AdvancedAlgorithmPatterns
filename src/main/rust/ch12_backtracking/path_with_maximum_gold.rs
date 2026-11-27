impl Solution {
    pub fn get_maximum_gold(mut grid: Vec<Vec<i32>>) -> i32 {
        let rows = grid.len();
        let cols = grid.first().map_or(0, Vec::len);
        let mut best = 0;

        for r in 0..rows {
            for c in 0..cols {
                if grid[r][c] > 0 {
                    best = best.max(Self::dfs(&mut grid, r, c));
                }
            }
        }

        best
    }

    fn dfs(grid: &mut Vec<Vec<i32>>, r: usize, c: usize) -> i32 {
        let rows = grid.len();
        let cols = grid[0].len();
        let gold = grid[r][c];
        if gold == 0 {
            return 0;
        }

        grid[r][c] = 0;
        let mut max_sub_path = 0;

        if c + 1 < cols {
            max_sub_path = max_sub_path.max(Self::dfs(grid, r, c + 1));
        }
        if c > 0 {
            max_sub_path = max_sub_path.max(Self::dfs(grid, r, c - 1));
        }
        if r + 1 < rows {
            max_sub_path = max_sub_path.max(Self::dfs(grid, r + 1, c));
        }
        if r > 0 {
            max_sub_path = max_sub_path.max(Self::dfs(grid, r - 1, c));
        }

        grid[r][c] = gold;
        gold + max_sub_path
    }
}
