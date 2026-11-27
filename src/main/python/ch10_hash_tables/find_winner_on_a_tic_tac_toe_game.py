def tictactoe(moves: list[list[int]]) -> str:
    """
    @param moves: alternating A/B placements
    @return:      "A", "B", "Draw", or "Pending"
    """
    board = [[""] * 3 for _ in range(3)]

    def win(r, c, p):
        return (all(board[r][i] == p for i in range(3)) or
                all(board[i][c] == p for i in range(3)) or
                (r == c and all(board[i][i] == p for i in range(3))) or
                (r + c == 2 and all(board[i][2 - i] == p for i in range(3))))

    for i, (r, c) in enumerate(moves):
        p = "A" if i % 2 == 0 else "B"
        board[r][c] = p
        if win(r, c, p):
            return p

    return "Draw" if len(moves) == 9 else "Pending"
