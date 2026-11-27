use std::cmp::Reverse;
use std::collections::BinaryHeap;

impl Solution {
    /// @param height_map m x n matrix of ground heights
    /// @return          total water volume trapped
    pub fn trap_rain_water(height_map: Vec<Vec<i32>>) -> i32 {
        let (rows, cols) = (height_map.len(), height_map[0].len());
        let mut visited = vec![vec![false; cols]; rows];
        // BinaryHeap is a max-heap; Reverse makes it a min-heap on (height, r, c)
        let mut pq: BinaryHeap<Reverse<(i32, usize, usize)>> = BinaryHeap::new();

        for r in 0..rows {                           // seed the boundary
            for &c in &[0, cols - 1] {
                pq.push(Reverse((height_map[r][c], r, c)));
                visited[r][c] = true;
            }
        }

        for c in 1..cols - 1 {
            for &r in &[0, rows - 1] {
                pq.push(Reverse((height_map[r][c], r, c)));
                visited[r][c] = true;
            }
        }

        let mut water = 0;

        while let Some(Reverse((h, r, c))) = pq.pop() {   // the weakest wall now
            for (nr, nc) in [(r + 1, c), (r.wrapping_sub(1), c), (r, c + 1), (r, c.wrapping_sub(1))] {
                if nr < rows && nc < cols && !visited[nr][nc] {
                    visited[nr][nc] = true;
                    water += (h - height_map[nr][nc]).max(0);
                    pq.push(Reverse((h.max(height_map[nr][nc]), nr, nc)));
                }
            }
        }

        water
    }
}
