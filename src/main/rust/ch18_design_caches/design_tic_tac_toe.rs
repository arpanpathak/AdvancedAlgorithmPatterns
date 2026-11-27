struct TicTacToe {
    rows: Vec<i32>,
    cols: Vec<i32>,
    diag: i32,
    anti: i32,
    n: i32,
}

impl TicTacToe {
    fn new(n: i32) -> Self {
        Self { rows: vec![0; n as usize], cols: vec![0; n as usize], diag: 0, anti: 0, n }
    }

    /// @param row    move row
    /// @param col    move col
    /// @param player 1 or 2
    /// @return       winner (1/2) or 0
    fn r#move(&mut self, row: i32, col: i32, player: i32) -> i32 {
        let mark = if player == 1 { 1 } else { -1 };

        self.rows[row as usize] += mark;
        self.cols[col as usize] += mark;
        if row == col { self.diag += mark; }
        if row + col == self.n - 1 { self.anti += mark; }

        let won = [self.rows[row as usize], self.cols[col as usize], self.diag, self.anti]
            .iter().any(|&v| v == self.n || v == -self.n);
        if won { player } else { 0 }
    }
}
