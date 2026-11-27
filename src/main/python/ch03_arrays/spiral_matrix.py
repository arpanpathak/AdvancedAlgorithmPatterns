def spiral_order(matrix: list[list[int]]) -> list[int]:
    """
    @param matrix: the m x n matrix to read in spiral order
    @return:       all elements of matrix in spiral order
    """
    result: list[int] = []
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1

    while top <= bottom and left <= right:
        for j in range(left, right + 1):
            result.append(matrix[top][j])     # top row
        top += 1

        for i in range(top, bottom + 1):
            result.append(matrix[i][right])   # right column
        right -= 1
        if top <= bottom:                     # guard for odd dimensions
            for j in range(right, left - 1, -1):
                result.append(matrix[bottom][j])  # bottom row
            bottom -= 1
        if left <= right:                     # guard for odd dimensions
            for i in range(bottom, top - 1, -1):
                result.append(matrix[i][left])    # left column
            left += 1

    return result
