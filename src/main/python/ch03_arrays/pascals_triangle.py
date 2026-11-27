def generate(num_rows: int) -> list[list[int]]:
    """
    @param num_rows: number of rows
    @return:         Pascal's triangle rows
    """
    result = [[1] * (i + 1) for i in range(num_rows)]   # edges are 1

    for i in range(2, num_rows):
        for j in range(1, i):
            result[i][j] = result[i - 1][j - 1] + result[i - 1][j]

    return result
