def is_valid_sudoku(board: list[list[str]]) -> bool:
    """
    @param board: 9x9 Sudoku board with '.' for empty cells
    @return:       true iff no row, column, or 3x3 box contains duplicates
    """
    rows = [set() for _ in range(9)]
    cols = [set() for _ in range(9)]
    boxes = [set() for _ in range(9)]

    for i in range(9):
        for j in range(9):
            c = board[i][j]
            if c == ".":
                continue

            box = (i // 3) * 3 + j // 3             # 0..8 box index
            if c in rows[i] or c in cols[j] or c in boxes[box]:
                return False
            rows[i].add(c)
            cols[j].add(c)
            boxes[box].add(c)

    return True
