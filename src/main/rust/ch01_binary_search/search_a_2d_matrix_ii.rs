use std::cmp::Ordering;

impl Solution {
    /// @param matrix row-and-column sorted matrix
    /// @param target search value
    /// @return       true iff found
    pub fn search_matrix(matrix: Vec<Vec<i32>>, target: i32) -> bool {
        if matrix.is_empty() || matrix[0].is_empty() {
            return false;
        }
        let (mut row, mut col) = (matrix.len() as i32 - 1, 0usize);

        while row >= 0 && col < matrix[0].len() {
            match matrix[row as usize][col].cmp(&target) {
                Ordering::Equal => return true,
                Ordering::Greater => row -= 1,
                Ordering::Less => col += 1,
            }
        }

        false
    }
}
