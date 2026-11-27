def transpose(matrix: list[list[int]]) -> list[list[int]]:
    """
    @param matrix: input matrix
    @return:       transposed matrix
    """
    return [[matrix[i][j] for i in range(len(matrix))] for j in range(len(matrix[0]))]
