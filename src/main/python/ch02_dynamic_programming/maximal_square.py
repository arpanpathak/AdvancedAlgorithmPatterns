def maximal_square(matrix: list[list[str]]) -> int:
    """
    @param matrix: binary matrix of '0'/'1'
    @return:       area of the largest all-1 square
    """
    m, n = len(matrix), len(matrix[0])
    dp = [[0] * n for _ in range(m)]
    max_size = 0

    for i in range(m):
        for j in range(n):
            if matrix[i][j] == "1":
                if i == 0 or j == 0:
                    dp[i][j] = 1                     # boundary cell
                else:
                    dp[i][j] = min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1]) + 1
                max_size = max(max_size, dp[i][j])

    return max_size * max_size                       # area
