class ConstructQuadTree {
    bool uniform(std::vector<std::vector<int>>& grid, int row, int col, int size) {
        int first = grid[row][col];

        for (int r = row; r < row + size; r++)
            for (int c = col; c < col + size; c++)
                if (grid[r][c] != first) return false;
        return true;
    }

    Node* build(std::vector<std::vector<int>>& grid, int row, int col, int size) {
        if (uniform(grid, row, col, size)) {
            return new Node(grid[row][col] == 1, true);
        }

        int h = size / 2;
        return new Node(true, false,
            build(grid, row, col, h),
            build(grid, row, col + h, h),
            build(grid, row + h, col, h),
            build(grid, row + h, col + h, h));
    }

public:
    /**
     * @param grid n x n grid (n a power of 2)
     * @return     quad-tree root
     */
    Node* construct(std::vector<std::vector<int>>& grid) {
        return build(grid, 0, 0, grid.size());
    }
};
