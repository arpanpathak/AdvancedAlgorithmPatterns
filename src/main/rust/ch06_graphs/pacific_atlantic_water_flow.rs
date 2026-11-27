use std::collections::VecDeque;

impl Solution {
    /// @param heights elevation grid
    /// @return        cells draining to both oceans
    pub fn pacific_atlantic(heights: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
        let (m, n) = (heights.len(), heights[0].len());

        fn bfs(starts: Vec<(usize, usize)>, h: &[Vec<i32>],
               m: usize, n: usize) -> Vec<Vec<bool>> {
            const DIRS: [(i32, i32); 4] = [(1, 0), (-1, 0), (0, 1), (0, -1)];
            let mut reach = vec![vec![false; n]; m];
            let mut queue = VecDeque::new();

            for &(r, c) in &starts { reach[r][c] = true; queue.push_back((r, c)); }

            while let Some((r, c)) = queue.pop_front() {
                for (dr, dc) in DIRS {
                    let (nr, nc) = (r as i32 + dr, c as i32 + dc);
                    if nr >= 0 && nr < m as i32 && nc >= 0 && nc < n as i32 {
                        let (ur, uc) = (nr as usize, nc as usize);
                        if !reach[ur][uc] && h[ur][uc] >= h[r][c] {
                            reach[ur][uc] = true;
                            queue.push_back((ur, uc));
                        }
                    }
                }
            }

            reach
        }

        let pacific = bfs((0..m).map(|r| (r, 0)).chain((0..n).map(|c| (0, c))).collect(),
                          &heights, m, n);
        let atlantic = bfs((0..m).map(|r| (r, n - 1)).chain((0..n).map(|c| (m - 1, c))).collect(),
                           &heights, m, n);

        let mut result = Vec::new();

        for r in 0..m {
            for c in 0..n {
                if pacific[r][c] && atlantic[r][c] { result.push(vec![r as i32, c as i32]); }
            }
        }

        result
    }
}
