impl Solution {
    /// @param matrix the n x n matrix to rotate 90° clockwise in place
    pub fn rotate(matrix: &mut Vec<Vec<i32>>) {
        let n = matrix.len();

        for i in 0..n {                       // transpose
            for j in i..n {
                let tmp = matrix[i][j];
                matrix[i][j] = matrix[j][i];
                matrix[j][i] = tmp;
            }
        }

        for row in matrix.iter_mut() {        // reverse each row
            row.reverse();
        }
    }
}
