def longest_increasing_path(matrix: list[list[int]]) -> int:
    """
    @param matrix: grid
    @return:       longest increasing path
    """
    m, n = len(matrix), len(matrix[0])
    cache = [[0] * n for _ in range(m)]
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))

    def dfs(i: int, j: int) -> int:
        if cache[i][j]:
            return cache[i][j]

        best = 1

        for di, dj in dirs:
            ni, nj = i + di, j + dj

            if 0 <= ni < m and 0 <= nj < n and matrix[ni][nj] > matrix[i][j]:
                best = max(best, 1 + dfs(ni, nj))

        cache[i][j] = best
        return best

    return max(dfs(i, j) for i in range(m) for j in range(n))
