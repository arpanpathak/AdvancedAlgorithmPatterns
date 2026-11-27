use std::collections::HashMap;

impl Solution {
    /// @param grid n x n grid
    /// @return     count of equal row/column pairs
    pub fn equal_pairs(grid: Vec<Vec<i32>>) -> i32 {
        let n = grid.len();
        let mut rows: HashMap<Vec<i32>, i32> = HashMap::new();

        for row in &grid {
            *rows.entry(row.clone()).or_insert(0) += 1;
        }

        let mut count = 0;

        for c in 0..n {
            let col: Vec<i32> = (0..n).map(|r| grid[r][c]).collect();
            count += rows.get(&col).map_or(0, |&v| v);
        }

        count
    }
}
