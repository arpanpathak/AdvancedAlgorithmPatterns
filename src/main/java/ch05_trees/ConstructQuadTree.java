public class ConstructQuadTree {
    static class Node {
        public boolean val, isLeaf;
        public Node topLeft, topRight, bottomLeft, bottomRight;

        public Node(boolean val, boolean isLeaf) { this.val = val; this.isLeaf = isLeaf; }

        public Node(boolean val, boolean isLeaf, Node tl, Node tr, Node bl, Node br) {
            this.val = val;
            this.isLeaf = isLeaf;
            this.topLeft = tl;
            this.topRight = tr;
            this.bottomLeft = bl;
            this.bottomRight = br;
        }
    }

    private boolean uniform(int[][] grid, int row, int col, int size) {
        int first = grid[row][col];

        for (int r = row; r < row + size; r++)
            for (int c = col; c < col + size; c++)
                if (grid[r][c] != first) return false;
        return true;
    }

    private Node build(int[][] grid, int row, int col, int size) {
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

    /**
     * @param grid n x n grid (n a power of 2)
     * @return     quad-tree root
     */
    public Node construct(int[][] grid) {
        return build(grid, 0, 0, grid.length);
    }
}
