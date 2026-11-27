def num_islands2(m: int, n: int, positions: list[list[int]]) -> list[int]:
    """
    @param m:         rows
    @param n:         cols
    @param positions: placements in order
    @return:          island count after each placement
    """
    parent = [-1] * (m * n)
    result = []
    dirs = ((0, 1), (1, 0), (0, -1), (-1, 0))
    count = 0

    def find(i):
        if parent[i] != i:
            parent[i] = find(parent[i])

        return parent[i]

    for r, c in positions:
        idx = r * n + c
        if parent[idx] != -1:
            result.append(count)
            continue

        parent[idx] = idx
        count += 1

        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n and parent[nr * n + nc] != -1:
                a, b = find(idx), find(nr * n + nc)
                if a != b:
                    parent[a] = b
                    count -= 1

        result.append(count)

    return result
