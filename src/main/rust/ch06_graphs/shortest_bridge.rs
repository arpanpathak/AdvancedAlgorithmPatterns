use std::collections::VecDeque;

impl Solution {
    /// @param grid 0/1 grid with two islands
    /// @return     min water cells to flip
    pub fn shortest_bridge(grid: Vec<Vec<i32>>) -> i32 {
        let n = grid.len();
        let dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)];
        let mut g = grid;
        let mut queue: VecDeque<(usize, usize)> = VecDeque::new();

        fn dfs(g: &mut Vec<Vec<i32>>, x: i32, y: i32, queue: &mut VecDeque<(usize, usize)>) {
            let n = g.len() as i32;
            if x < 0 || y < 0 || x >= n || y >= n || g[x as usize][y as usize] != 1 { return; }
            g[x as usize][y as usize] = 2;
            queue.push_back((x as usize, y as usize));

            for (dx, dy) in [(0, 1), (1, 0), (0, -1), (-1, 0)] {
                dfs(g, x + dx, y + dy, queue);
            }
        }

        'outer: for i in 0..n {
            for j in 0..n {
                if g[i][j] == 1 { dfs(&mut g, i as i32, j as i32, &mut queue); break 'outer; }
            }
        }

        let mut distance = 0;

        while !queue.is_empty() {
            for _ in 0..queue.len() {
                let (x, y) = queue.pop_front().unwrap();

                for (dx, dy) in dirs {
                    let (nx, ny) = (x as i32 + dx, y as i32 + dy);
                    if nx < 0 || ny < 0 || nx >= n as i32 || ny >= n as i32 { continue; }
                    let (ux, uy) = (nx as usize, ny as usize);

                    if g[ux][uy] == 1 { return distance; }
                    if g[ux][uy] == 0 {
                        g[ux][uy] = 2;
                        queue.push_back((ux, uy));
                    }
                }
            }
            distance += 1;
        }
        -1
    }
}
