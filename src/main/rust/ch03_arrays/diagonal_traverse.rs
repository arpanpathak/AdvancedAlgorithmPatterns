impl Solution {
    /// @param mat input matrix
    /// @return    zigzag diagonal order
    pub fn find_diagonal_order(mat: Vec<Vec<i32>>) -> Vec<i32> {
        let (m, n) = (mat.len() as i32, mat[0].len() as i32);
        let mut result = Vec::with_capacity((m * n) as usize);
        let (mut r, mut c) = (0i32, 0i32);
        let mut up = true;

        while result.len() < (m * n) as usize {
            result.push(mat[r as usize][c as usize]);

            if up {
                if c == n - 1 { r += 1; up = false; }
                else if r == 0 { c += 1; up = false; }
                else { r -= 1; c += 1; }
            } else {
                if r == m - 1 { c += 1; up = true; }
                else if c == 0 { r += 1; up = true; }
                else { r += 1; c -= 1; }
            }
        }

        result
    }
}
