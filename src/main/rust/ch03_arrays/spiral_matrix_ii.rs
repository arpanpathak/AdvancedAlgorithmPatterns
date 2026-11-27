impl Solution {
    /// @param n matrix size
    /// @return  spiral-filled n x n matrix
    pub fn generate_matrix(n: i32) -> Vec<Vec<i32>> {
        let n = n as usize;
        let mut matrix = vec![vec![0; n]; n];
        let (mut top, mut bottom, mut left, mut right) = (0usize, n - 1, 0usize, n - 1);
        let mut num = 1;

        while top <= bottom && left <= right {
            for i in left..=right { matrix[top][i] = num; num += 1; }
            top += 1;

            for i in top..=bottom { matrix[i][right] = num; num += 1; }
            right = right.wrapping_sub(1);

            for i in (left..=right).rev() { matrix[bottom][i] = num; num += 1; }
            bottom = bottom.wrapping_sub(1);

            for i in (top..=bottom).rev() { matrix[i][left] = num; num += 1; }
            left += 1;
        }

        matrix
    }
}
