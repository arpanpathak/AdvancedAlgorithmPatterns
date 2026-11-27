impl Solution {
    /// @param n board size
    /// @return  number of solutions
    pub fn total_n_queens(n: i32) -> i32 {
        let n = n as usize;
        let mut placed = vec![-1i32; n];
        let mut count = 0;

        fn safe(placed: &[i32], row: usize, col: i32) -> bool {
            (0..row).all(|r| placed[r] != col && (placed[r] - col).abs() != (row - r) as i32)
        }

        fn backtrack(placed: &mut [i32], n: usize, row: usize, count: &mut i32) {
            if row == n {
                *count += 1;
                return;
            }

            for col in 0..n as i32 {
                if safe(placed, row, col) {
                    placed[row] = col;
                    backtrack(placed, n, row + 1, count);
                }
            }
        }

        backtrack(&mut placed, n, 0, &mut count);
        count
    }
}
