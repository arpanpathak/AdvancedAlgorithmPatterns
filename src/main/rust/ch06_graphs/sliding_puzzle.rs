use std::collections::{HashSet, VecDeque};

impl Solution {
    /// @param board 2x3 puzzle board
    /// @return      min moves to "123450", or -1
    pub fn sliding_puzzle(board: Vec<Vec<i32>>) -> i32 {
        let start: String = board.iter().flatten().map(|v| (b'0' + *v as u8) as char).collect();
        if start == "123450" { return 0; }

        let dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)];
        let mut queue: VecDeque<(String, i32)> = VecDeque::new();
        let mut visited: HashSet<String> = HashSet::new();
        queue.push_back((start.clone(), 0));
        visited.insert(start);

        while let Some((cur, moves)) = queue.pop_front() {
            if cur == "123450" { return moves; }

            let z = cur.find('0').unwrap();
            let (r, c) = (z / 3, z % 3);

            for (dr, dc) in dirs {
                let (nr, nc) = (r as i32 + dr, c as i32 + dc);
                if nr >= 0 && nr < 2 && nc >= 0 && nc < 3 {
                    let mut chars: Vec<char> = cur.chars().collect();
                    let swap = nr as usize * 3 + nc as usize;
                    chars.swap(z, swap);

                    let next: String = chars.into_iter().collect();
                    if visited.insert(next.clone()) {
                        queue.push_back((next, moves + 1));
                    }
                }
            }
        }
        -1
    }
}
