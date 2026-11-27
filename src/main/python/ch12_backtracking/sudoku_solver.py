def solve_sudoku(board: list[list[str]]) -> None:
    """
    @param board: 9x9 Sudoku board, '.' for empty cells; solved in place
    """
    def is_valid(row: int, col: int, ch: str) -> bool:
        for i in range(9):
            if board[row][i] == ch or board[i][col] == ch:
                return False                       # row & column
            br, bc = 3 * (row // 3) + i // 3, 3 * (col // 3) + i % 3
            if board[br][bc] == ch:
                return False                       # the 3x3 box

        return True

    def solve() -> bool:
        for row in range(9):
            for col in range(9):
                if board[row][col] == ".":         # an empty cell
                    for ch in "123456789":
                        if is_valid(row, col, ch):
                            board[row][col] = ch   # choose
                            if solve():
                                return True        # this digit led to a solution
                            board[row][col] = "."  # undo (the backtrack)

                    return False                   # no digit works here: dead end

        return True                                # no empty cells: solved

    solve()
