impl Solution {
    /// @param moves alternating A/B placements
    /// @return      "A", "B", "Draw", or "Pending"
    pub fn tictactoe(moves: Vec<Vec<i32>>) -> String {
        let mut board = [[' '; 3]; 3];

        for (i, m) in moves.iter().enumerate() {
            let p = if i % 2 == 0 { 'A' } else { 'B' };
            let (r, c) = (m[0] as usize, m[1] as usize);
            board[r][c] = p;

            let row = (0..3).all(|i| board[r][i] == p);
            let col = (0..3).all(|i| board[i][c] == p);
            let diag = (0..3).all(|i| board[i][i] == p);
            let anti = (0..3).all(|i| board[i][2 - i] == p);

            if row || col || diag || anti {
                return p.to_string();
            }
        }

        if moves.len() == 9 { "Draw".into() } else { "Pending".into() }
    }
}
