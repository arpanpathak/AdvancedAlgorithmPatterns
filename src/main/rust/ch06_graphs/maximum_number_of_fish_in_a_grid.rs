use std::collections::VecDeque;

impl Solution {
    pub fn find_max_fish(mut grid: Vec<Vec<i32>>) -> i32 {
        let rows = grid.len();
        let cols = grid.first().map_or(0, Vec::len);
        const DIRECTIONS: [(isize, isize); 4] = [(1, 0), (0, 1), (-1, 0), (0, -1)];

        let mut max_fish = 0;

        for r in 0..rows {
            for c in 0..cols {
                if grid[r][c] <= 0 {
                    continue;
                }

                let mut total = grid[r][c];
                grid[r][c] = 0;

                let mut queue = VecDeque::new();
                queue.push_back((r, c));

                while let Some((cr, cc)) = queue.pop_front() {
                    for (dr, dc) in DIRECTIONS {
                        let Some(nr) = cr.checked_add_signed(dr) else {
                            continue;
                        };
                        let Some(nc) = cc.checked_add_signed(dc) else {
                            continue;
                        };

                        if nr >= rows || nc >= cols || grid[nr][nc] <= 0 {
                            continue;
                        }

                        total += grid[nr][nc];
                        grid[nr][nc] = 0;
                        queue.push_back((nr, nc));
                    }
                }

                max_fish = max_fish.max(total);
            }
        }

        max_fish
    }
}
