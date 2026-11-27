impl Solution {
    /// @param matrix the m x n matrix to read in spiral order
    /// @return       all elements of matrix in spiral order
    pub fn spiral_order(matrix: Vec<Vec<i32>>) -> Vec<i32> {
        if matrix.is_empty() || matrix[0].is_empty() {
            return Vec::new();
        }
        let mut result = Vec::with_capacity(matrix.len() * matrix[0].len());
        let (mut top, mut bottom) = (0usize, matrix.len() - 1);
        let (mut left, mut right) = (0usize, matrix[0].len() - 1);

        while top <= bottom && left <= right {
            for j in left..=right { result.push(matrix[top][j]); }
            top += 1;

            for i in top..=bottom { result.push(matrix[i][right]); }
            if right == 0 { break; }
            right -= 1;
            if top <= bottom {
                for j in (left..=right).rev() { result.push(matrix[bottom][j]); }
                if bottom == 0 { break; }
                bottom -= 1;
            }
            if left <= right {
                for i in (top..=bottom).rev() { result.push(matrix[i][left]); }
                left += 1;
            }
        }

        result
    }
}
