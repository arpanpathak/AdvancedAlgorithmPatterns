impl Solution {
    /// @param matrix input matrix
    /// @return       true iff every diagonal is uniform
    pub fn is_toeplitz_matrix(matrix: Vec<Vec<i32>>) -> bool {
        (1..matrix.len()).all(|r| {
            (1..matrix[0].len()).all(|c| matrix[r][c] == matrix[r - 1][c - 1])
        })
    }
}
