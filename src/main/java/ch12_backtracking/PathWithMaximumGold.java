public class PathWithMaximumGold {
    private static final int[][] DIRS = {{0, 1}, {0, -1}, {1, 0}, {-1, 0}};

    public int getMaximumGold(int[][] grid) {
        int maxGold = 0;

        for (int r = 0; r < grid.length; r++) {
            for (int c = 0; c < grid[0].length; c++) {
                if (grid[r][c] > 0) {
                    maxGold = Math.max(maxGold, dfs(grid, r, c));
                }
            }
        }

        return maxGold;
    }

    private int dfs(int[][] grid, int r, int c) {
        if (r < 0 || r >= grid.length || c < 0 || c >= grid[0].length || grid[r][c] == 0) {
            return 0;
        }

        int gold = grid[r][c];
        grid[r][c] = 0;

        int maxSubPath = 0;

        for (int[] d : DIRS) {
            maxSubPath = Math.max(maxSubPath, dfs(grid, r + d[0], c + d[1]));
        }

        grid[r][c] = gold;
        return gold + maxSubPath;
    }
}
