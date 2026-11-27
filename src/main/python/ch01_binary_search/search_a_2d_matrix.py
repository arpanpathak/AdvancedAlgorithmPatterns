def search_matrix(matrix: list[list[int]], target: int) -> bool:
    """
    @param matrix: the m x n matrix, rows sorted and first-of-row > last-of-previous-row
    @param target: the value to find
    @return:       True iff target is present in the matrix
    """
    if not matrix or not matrix[0]:
        return False
    m, n = len(matrix), len(matrix[0])
    left, right = 0, m * n - 1

    while left <= right:
        mid = left + (right - left) // 2
        value = matrix[mid // n][mid % n]      # row-major unrolling
        if value == target:
            return True
        if value < target:
            left = mid + 1
        else:
            right = mid - 1

    return False
