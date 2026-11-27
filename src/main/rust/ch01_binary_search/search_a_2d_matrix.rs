use std::cmp::Ordering;

impl Solution {
    /// @param matrix the m x n matrix, rows sorted and first-of-row > last-of-previous-row
    /// @param target the value to find
    /// @return       true iff target is present in the matrix
    pub fn search_matrix(matrix: Vec<Vec<i32>>, target: i32) -> bool {
        if matrix.is_empty() || matrix[0].is_empty() {
            return false;
        }
        let (m, n) = (matrix.len(), matrix[0].len());
        let (mut left, mut right) = (0usize, m * n - 1);

        while left <= right {
            let mid = left + (right - left) / 2;
            match matrix[mid / n][mid % n].cmp(&target) {
                Ordering::Equal => return true,
                Ordering::Less => left = mid + 1,
                Ordering::Greater => {
                    if mid == 0 {
                        break;
                    }
                    right = mid - 1;
                }
            }
        }

        false
    }
}
