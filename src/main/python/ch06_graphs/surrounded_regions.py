from collections import deque

def solve(board: list[list[str]]) -> None:
    """
    @param board: grid of 'X' and 'O' (modified in place)
    """
    m, n = len(board), len(board[0])
    queue = deque()

    for i in range(m):
        if board[i][0] == "O":
            queue.append((i, 0))
        if board[i][n - 1] == "O":
            queue.append((i, n - 1))
    for j in range(n):
        if board[0][j] == "O":
            queue.append((0, j))
        if board[m - 1][j] == "O":
            queue.append((m - 1, j))

    while queue:
        x, y = queue.popleft()
        board[x][y] = "#"                    # survivor mark

        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < m and 0 <= ny < n and board[nx][ny] == "O":
                queue.append((nx, ny))

    for i in range(m):
        for j in range(n):
            if board[i][j] == "#":
                board[i][j] = "O"
            elif board[i][j] == "O":
                board[i][j] = "X"
