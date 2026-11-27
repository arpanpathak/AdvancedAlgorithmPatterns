import java.util.*;

public class CherryPickup {
    private int n;
    private int[][] grid;
    private int[][][] memo;

    private int dfs(int row, int c1, int c2) {
        int row2 = row + c1 - c2;
        if (row >= n || c1 >= n || row2 >= n || c2 >= n) return Integer.MIN_VALUE;
        if (grid[row][c1] == -1 || grid[row2][c2] == -1) return Integer.MIN_VALUE;

        if (memo[row][c1][c2] != Integer.MIN_VALUE) return memo[row][c1][c2];
        if (row == n - 1 && c1 == n - 1 && c2 == n - 1) return grid[n - 1][n - 1];

        int cherries = grid[row][c1] + (c1 == c2 ? 0 : grid[row2][c2]);
        cherries += Math.max(Math.max(dfs(row + 1, c1, c2), dfs(row + 1, c1, c2 + 1)),
                             Math.max(dfs(row + 1, c1 + 1, c2), dfs(row + 1, c1 + 1, c2 + 1)));
        return memo[row][c1][c2] = cherries;
    }

    /**
     * @param grid cherry grid (1 cherry, 0 empty, -1 blocked)
     * @return     max cherries collected on the round trip
     */
    public int cherryPickup(int[][] grid) {
        this.grid = grid;
        n = grid.length;
        memo = new int[n][n][n];

        for (int[][] a : memo) for (int[] b : a) Arrays.fill(b, Integer.MIN_VALUE);
        return Math.max(0, dfs(0, 0, 0));
    }
}
