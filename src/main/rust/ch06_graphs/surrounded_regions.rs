use std::collections::VecDeque;

impl Solution {
    /// @param board grid of 'X' and 'O' (modified in place)
    pub fn solve(board: &mut Vec<Vec<char>>) {
        let (m, n) = (board.len(), board[0].len());
        let mut queue = VecDeque::new();

        for i in 0..m {
            if board[i][0] == 'O' { queue.push_back((i, 0)); }
            if board[i][n - 1] == 'O' { queue.push_back((i, n - 1)); }
        }

        for j in 0..n {
            if board[0][j] == 'O' { queue.push_back((0, j)); }
            if board[m - 1][j] == 'O' { queue.push_back((m - 1, j)); }
        }

        let dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)];

        while let Some((x, y)) = queue.pop_front() {
            board[x][y] = '#';               // survivor mark

            for (dx, dy) in dirs {
                let (nx, ny) = (x as i32 + dx, y as i32 + dy);
                if nx >= 0 && nx < m as i32 && ny >= 0 && ny < n as i32 && board[nx as usize][ny as usize] == 'O' {
                    queue.push_back((nx as usize, ny as usize));
                }
            }
        }

        for i in 0..m {
            for j in 0..n {
                if board[i][j] == '#' { board[i][j] = 'O'; }
                else if board[i][j] == 'O' { board[i][j] = 'X'; }
            }
        }
    }
}
