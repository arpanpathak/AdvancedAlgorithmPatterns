class TicTacToe:
    def __init__(self, n: int):
        self.n = n
        self.rows = [0] * n
        self.cols = [0] * n
        self.diag = 0
        self.anti = 0

    def move(self, row: int, col: int, player: int) -> int:
        mark = 1 if player == 1 else -1

        self.rows[row] += mark
        self.cols[col] += mark
        if row == col:
            self.diag += mark
        if row + col == self.n - 1:
            self.anti += mark

        if (self.rows[row] == self.n or self.cols[col] == self.n or
                self.diag == self.n or self.anti == self.n or
                self.rows[row] == -self.n or self.cols[col] == -self.n or
                self.diag == -self.n or self.anti == -self.n):
            return player

        return 0
