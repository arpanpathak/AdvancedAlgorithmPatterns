def find_diagonal_order(mat: list[list[int]]) -> list[int]:
    """
    @param mat: input matrix
    @return:    zigzag diagonal order
    """
    m, n = len(mat), len(mat[0])
    result = []
    r = c = 0
    up = True

    while len(result) < m * n:
        result.append(mat[r][c])

        if up:
            if c == n - 1:
                r += 1
                up = False
            elif r == 0:
                c += 1
                up = False
            else:
                r -= 1
                c += 1
        else:
            if r == m - 1:
                c += 1
                up = True
            elif c == 0:
                r += 1
                up = True
            else:
                r += 1
                c -= 1

    return result
