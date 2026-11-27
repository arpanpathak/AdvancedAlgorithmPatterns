use std::collections::{HashMap, HashSet};

impl Solution {
    /// @param grid 0/1 grid (mutated with island IDs)
    /// @return     max island area after flipping one 0
    pub fn largest_island(mut grid: Vec<Vec<i32>>) -> i32 {
        let n = grid.len();
        let dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)];
        let mut sizes: HashMap<i32, i32> = HashMap::new();
        let mut best = 0;
        let mut island_id = 2;

        fn dfs(grid: &mut Vec<Vec<i32>>, r: i32, c: i32, id: i32, dirs: &[(i32, i32)]) -> i32 {
            if r < 0 || c < 0 || r >= grid.len() as i32 || c >= grid[0].len() as i32
                || grid[r as usize][c as usize] != 1 { return 0; }
            grid[r as usize][c as usize] = id;
            1 + dirs.iter().map(|&(dr, dc)| dfs(grid, r + dr, c + dc, id, dirs)).sum::<i32>()
        }

        for r in 0..n {
            for c in 0..n {
                if grid[r][c] == 1 {
                    let size = dfs(&mut grid, r as i32, c as i32, island_id, &dirs);
                    sizes.insert(island_id, size);
                    best = best.max(size);
                    island_id += 1;
                }
            }
        }

        for r in 0..n {
            for c in 0..n {
                if grid[r][c] == 0 {
                    let mut seen = HashSet::new();

                    for (dr, dc) in dirs {
                        let (nr, nc) = (r as i32 + dr, c as i32 + dc);
                        if nr >= 0 && nc >= 0 && nr < n as i32 && nc < n as i32 && grid[nr as usize][nc as usize] > 1 {
                            seen.insert(grid[nr as usize][nc as usize]);
                        }
                    }
                    best = best.max(1 + seen.iter().map(|i| sizes[i]).sum::<i32>());
                }
            }
        }

        best
    }
}
