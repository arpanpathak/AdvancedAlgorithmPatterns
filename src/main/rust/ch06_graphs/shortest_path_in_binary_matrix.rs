use std::collections::VecDeque;

impl Solution {
    pub fn shortest_path_binary_matrix(mut grid: Vec<Vec<i32>>) -> i32 {
        let n = grid.len();
        let m = grid.first().map_or(0, Vec::len);
        if n == 0 || m == 0 || grid[0][0] == 1 || grid[n - 1][m - 1] == 1 {
            return -1;
        }

        const DIRECTIONS: [(isize, isize); 8] = [
            (-1, 0), (1, 0), (0, -1), (0, 1),
            (-1, -1), (-1, 1), (1, -1), (1, 1),
        ];

        let mut queue = VecDeque::new();
        grid[0][0] = 2;
        queue.push_back((0usize, 0usize, 1i32));

        while let Some((row, col, dist)) = queue.pop_front() {
            if row == n - 1 && col == m - 1 {
                return dist;
            }

            for (dr, dc) in DIRECTIONS {
                let Some(nr) = row.checked_add_signed(dr) else {
                    continue;
                };
                let Some(nc) = col.checked_add_signed(dc) else {
                    continue;
                };

                if nr >= n || nc >= m || grid[nr][nc] != 0 {
                    continue;
                }

                grid[nr][nc] = 2;
                queue.push_back((nr, nc, dist + 1));
            }
        }

        -1
    }
}
