impl Solution {
    /// @param n board size
    /// @return  all n-queens configurations as string boards
    pub fn solve_n_queens(n: i32) -> Vec<Vec<String>> {
        let n = n as usize;
        let mut placed = vec![usize::MAX; n];
        let mut results = Vec::new();

        fn is_safe(row: usize, col: usize, placed: &[usize]) -> bool {
            (0..row).all(|prev| placed[prev] != col && prev.abs_diff(row) != placed[prev].abs_diff(col))
        }

        fn dfs(row: usize, n: usize, placed: &mut [usize], results: &mut Vec<Vec<String>>) {
            if row == n {
                let board = placed
                    .iter()
                    .map(|&c| {
                        let mut s = vec!['.'; n];
                        s[c] = 'Q';
                        s.into_iter().collect()
                    })
                    .collect();
                results.push(board);
                return;
            }

            for col in 0..n {
                if is_safe(row, col, placed) {
                    placed[row] = col;
                    dfs(row + 1, n, placed, results);
                    placed[row] = usize::MAX;
                }
            }
        }

        dfs(0, n, &mut placed, &mut results);
        results
    }
}
