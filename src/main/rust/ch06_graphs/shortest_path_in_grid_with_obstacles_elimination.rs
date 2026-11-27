use std::collections::VecDeque;

impl Solution {
    /// @param grid 0/1 grid
    /// @param k    max obstacle eliminations
    /// @return     shortest path length or -1
    pub fn shortest_path(grid: Vec<Vec<i32>>, k: i32) -> i32 {
        let (rows, cols) = (grid.len(), grid[0].len());
        let dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)];

        let mut visited = vec![vec![-1; cols]; rows];
        let mut queue: VecDeque<(usize, usize, i32, i32)> = VecDeque::new();
        queue.push_back((0, 0, 0, k));
        visited[0][0] = k;

        while let Some((r, c, steps, remaining)) = queue.pop_front() {
            if r == rows - 1 && c == cols - 1 { return steps; }

            for (dr, dc) in dirs {
                let nr = r as i32 + dr;
                let nc = c as i32 + dc;

                if nr >= 0 && nc >= 0 && (nr as usize) < rows && (nc as usize) < cols {
                    let nk = remaining - grid[nr as usize][nc as usize];
                    if nk >= 0 && nk > visited[nr as usize][nc as usize] {
                        visited[nr as usize][nc as usize] = nk;
                        queue.push_back((nr as usize, nc as usize, steps + 1, nk));
                    }
                }
            }
        }
        -1
    }
}
