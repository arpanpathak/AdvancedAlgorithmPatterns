use std::collections::VecDeque;

impl Solution {
    /// @param grid 0=empty, 1=fresh, 2=rotten
    /// @return     minutes until no fresh orange, or -1
    pub fn oranges_rotting(mut grid: Vec<Vec<i32>>) -> i32 {
        let (rows, cols) = (grid.len(), grid[0].len());
        let mut queue: VecDeque<(usize, usize)> = VecDeque::new();
        let mut fresh = 0;

        for r in 0..rows {                          // seed sources, count fresh
            for c in 0..cols {
                match grid[r][c] {
                    2 => queue.push_back((r, c)),
                    1 => fresh += 1,
                    _ => {}
                }
            }
        }

        if fresh == 0 { return 0; }

        let dirs = [(0i32, 1i32), (1, 0), (0, -1), (-1, 0)];
        let mut minutes = 0;

        while !queue.is_empty() {
            let size = queue.len();                 // one minute = one full level

            for _ in 0..size {
                let (r, c) = queue.pop_front().unwrap();

                for (dr, dc) in dirs {
                    let (nr, nc) = (r as i32 + dr, c as i32 + dc);
                    if nr >= 0 && nr < rows as i32 && nc >= 0 && nc < cols as i32
                       && grid[nr as usize][nc as usize] == 1 {
                        grid[nr as usize][nc as usize] = 2;   // rot it
                        fresh -= 1;
                        queue.push_back((nr as usize, nc as usize));
                    }
                }
            }
            minutes += 1;
        }
        if fresh == 0 { minutes - 1 } else { -1 }
    }
}
