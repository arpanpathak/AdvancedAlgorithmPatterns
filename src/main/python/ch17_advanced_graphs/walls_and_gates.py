from collections import deque

def walls_and_gates(rooms: list[list[int]]) -> None:
    """
    @param rooms: grid: -1 wall, 0 gate, 2^31-1 empty room (filled in place)
    """
    rows, cols = len(rooms), len(rooms[0])
    queue = deque()

    for r in range(rows):                    # seed all gates
        for c in range(cols):
            if rooms[r][c] == 0:
                queue.append((r, c))

    while queue:
        x, y = queue.popleft()

        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < rows and 0 <= ny < cols and rooms[nx][ny] == 2**31 - 1:
                rooms[nx][ny] = rooms[x][y] + 1    # nearest gate found
                queue.append((nx, ny))
