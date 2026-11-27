impl Solution {
    /// @param matrix grid
    /// @return       longest increasing path
    pub fn longest_increasing_path(matrix: Vec<Vec<i32>>) -> i32 {
        let (m, n) = (matrix.len(), matrix[0].len());
        let mut cache = vec![vec![0; n]; m];
        let dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)];

        fn dfs(i: usize, j: usize, matrix: &Vec<Vec<i32>>, cache: &mut Vec<Vec<i32>>,
               m: usize, n: usize, dirs: &[(i32, i32)]) -> i32 {
            if cache[i][j] != 0 { return cache[i][j]; }

            let mut best = 1;

            for (di, dj) in dirs {
                let ni = i as i32 + di;
                let nj = j as i32 + dj;

                if ni >= 0 && nj >= 0 && (ni as usize) < m && (nj as usize) < n
                    && matrix[ni as usize][nj as usize] > matrix[i][j] {
                    best = best.max(1 + dfs(ni as usize, nj as usize, matrix, cache, m, n, dirs));
                }
            }
            cache[i][j] = best;
            best
        }

        let mut best = 0;

        for i in 0..m {
            for j in 0..n {
                best = best.max(dfs(i, j, &matrix, &mut cache, m, n, &dirs));
            }
        }

        best
    }
}
