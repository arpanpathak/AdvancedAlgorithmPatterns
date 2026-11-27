def total_n_queens(n: int) -> int:
    """
    @param n: board size
    @return:  number of solutions
    """
    placed = [-1] * n
    count = 0

    def safe(row: int, col: int) -> bool:
        for r in range(row):
            if placed[r] == col or abs(placed[r] - col) == row - r:
                return False

        return True

    def backtrack(row: int) -> None:
        nonlocal count
        if row == n:
            count += 1
            return

        for col in range(n):
            if safe(row, col):
                placed[row] = col
                backtrack(row + 1)
                placed[row] = -1

    backtrack(0)
    return count
