use std::collections::VecDeque;

impl Solution {
    /// @param rooms grid: -1 wall, 0 gate, i32::MAX empty room (filled in place)
    pub fn walls_and_gates(rooms: &mut Vec<Vec<i32>>) {
        let (m, n) = (rooms.len(), rooms[0].len());
        let mut queue: VecDeque<(usize, usize)> = VecDeque::new();

        for i in 0..m {                                   // seed all gates
            for j in 0..n {
                if rooms[i][j] == 0 { queue.push_back((i, j)); }
            }
        }

        while let Some((x, y)) = queue.pop_front() {
            for (dx, dy) in [(0i32, 1i32), (0, -1), (1, 0), (-1, 0)] {
                let (nx, ny) = (x as i32 + dx, y as i32 + dy);
                if nx >= 0 && nx < m as i32 && ny >= 0 && ny < n as i32
                   && rooms[nx as usize][ny as usize] == i32::MAX {
                    rooms[nx as usize][ny as usize] = rooms[x][y] + 1;   // nearest gate
                    queue.push_back((nx as usize, ny as usize));
                }
            }
        }
    }
}
