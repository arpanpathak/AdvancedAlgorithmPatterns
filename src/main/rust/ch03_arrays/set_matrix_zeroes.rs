impl Solution {
    /// @param matrix m x n matrix (zeroed in place, O(1) space)
    pub fn set_zeroes(matrix: &mut Vec<Vec<i32>>) {
        let (m, n) = (matrix.len(), matrix[0].len());
        let first_row = matrix[0].iter().any(|&v| v == 0);       // snapshot
        let first_col = matrix.iter().any(|r| r[0] == 0);

        for i in 1..m {                                          // mark with the lanes
            for j in 1..n {
                if matrix[i][j] == 0 { matrix[i][0] = 0; matrix[0][j] = 0; }
            }
        }

        for i in 1..m {                                          // zero out by markers
            for j in 1..n {
                if matrix[i][0] == 0 || matrix[0][j] == 0 { matrix[i][j] = 0; }
            }
        }

        if first_row { for v in matrix[0].iter_mut() { *v = 0; } }
        if first_col { for r in matrix.iter_mut() { r[0] = 0; } }
    }
}
