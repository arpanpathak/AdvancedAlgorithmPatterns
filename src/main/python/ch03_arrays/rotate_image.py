def rotate(matrix: list[list[int]]) -> None:
    """
    @param matrix: the n x n matrix to rotate 90° clockwise in place
    """
    n = len(matrix)

    for i in range(n):                        # transpose
        for j in range(i, n):
            matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
    for row in matrix:                        # reverse each row
        row.reverse()
