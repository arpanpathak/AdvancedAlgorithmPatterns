from collections import deque

def sliding_puzzle(board: list[list[int]]) -> int:
    """
    @param board: 2x3 puzzle board
    @return:      min moves to "123450", or -1
    """
    start = "".join(str(v) for row in board for v in row)
    if start == "123450":
        return 0

    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))
    queue = deque([(start, 0)])
    visited = {start}

    while queue:
        cur, moves = queue.popleft()
        if cur == "123450":
            return moves

        z = cur.index("0")
        r, c = divmod(z, 3)

        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < 2 and 0 <= nc < 3:
                chars = list(cur)
                chars[z], chars[nr * 3 + nc] = chars[nr * 3 + nc], chars[z]
                nxt = "".join(chars)

                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, moves + 1))

    return -1
