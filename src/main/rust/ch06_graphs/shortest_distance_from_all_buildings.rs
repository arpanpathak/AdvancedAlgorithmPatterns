use std::collections::VecDeque;

impl Solution {
    /// @param grid 0/1/2 grid
    /// @return      min total distance or -1
    pub fn shortest_distance(mut grid: Vec<Vec<i32>>) -> i32 {
        let (rows, cols) = (grid.len(), grid[0].len());
        let mut total = vec![vec![0; cols]; rows];
        let dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)];
        let mut marker = 0;
        let mut buildings = 0;

        for r in 0..rows {
            for c in 0..cols {
                if grid[r][c] == 1 {
                    buildings += 1;
                    let mut queue: VecDeque<(usize, usize)> = VecDeque::new();
                    queue.push_back((r, c));
                    let mut dist = 1;

                    while !queue.is_empty() {
                        for _ in 0..queue.len() {
                            let (cr, cc) = queue.pop_front().unwrap();

                            for (dr, dc) in dirs {
                                let nr = cr as i32 + dr;
                                let nc = cc as i32 + dc;

                                if nr >= 0 && nc >= 0 && (nr as usize) < rows && (nc as usize) < cols
                                    && grid[nr as usize][nc as usize] == marker {
                                    grid[nr as usize][nc as usize] = marker - 1;
                                    total[nr as usize][nc as usize] += dist;
                                    queue.push_back((nr as usize, nc as usize));
                                }
                            }
                        }
                        dist += 1;
                    }
                    marker -= 1;
                }
            }
        }

        let mut best = i32::MAX;

        for r in 0..rows {
            for c in 0..cols {
                if grid[r][c] == marker { best = best.min(total[r][c]); }
            }
        }
        if best == i32::MAX { -1 } else { best }
    }
}
