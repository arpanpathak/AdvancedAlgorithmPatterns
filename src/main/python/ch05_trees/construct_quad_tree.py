class Node:
    def __init__(self, val, is_leaf, tl=None, tr=None, bl=None, br=None):
        self.val = val
        self.is_leaf = is_leaf
        self.top_left, self.top_right = tl, tr
        self.bottom_left, self.bottom_right = bl, br

def construct(grid: list[list[int]]) -> "Node":
    """
    @param grid: n x n grid (n a power of 2)
    @return:     quad-tree root
    """
    def uniform(row, col, size):
        first = grid[row][col]
        return all(grid[r][c] == first
                   for r in range(row, row + size)
                   for c in range(col, col + size))

    def build(row, col, size):
        if uniform(row, col, size):
            return Node(grid[row][col] == 1, True)

        h = size // 2
        return Node(True, False,
                    build(row, col, h),
                    build(row, col + h, h),
                    build(row + h, col, h),
                    build(row + h, col + h, h))

    return build(0, 0, len(grid))
