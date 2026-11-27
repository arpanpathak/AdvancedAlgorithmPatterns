public class MaxAreaOfIsland {
    private int rows, cols;

    private int dfs(int[][] grid, int r, int c) {
        if (r < 0 || c < 0 || r >= rows || c >= cols || grid[r][c] == 0) return 0;

        grid[r][c] = 0;                       // sink: visited
        return 1 + dfs(grid, r + 1, c) + dfs(grid, r - 1, c)
                 + dfs(grid, r, c + 1) + dfs(grid, r, c - 1);
    }

    /**
     * @param grid 0/1 grid
     * @return     max island area
     */
    public int maxAreaOfIsland(int[][] grid) {
        rows = grid.length;
        cols = grid[0].length;
        int best = 0;

        for (int r = 0; r < rows; r++)
            for (int c = 0; c < cols; c++)
                if (grid[r][c] == 1) best = Math.max(best, dfs(grid, r, c));

        return best;
    }
}
