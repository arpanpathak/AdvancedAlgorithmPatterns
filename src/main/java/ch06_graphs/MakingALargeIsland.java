import java.util.*;

public class MakingALargeIsland {
    private int n;
    private int[][] grid;
    private Map<Integer, Integer> sizes = new HashMap<>();
    private int[][] dirs = {{0, 1}, {0, -1}, {1, 0}, {-1, 0}};

    private int dfs(int r, int c, int id) {
        if (r < 0 || c < 0 || r >= n || c >= n || grid[r][c] != 1) return 0;
        grid[r][c] = id;

        int size = 1;

        for (int[] d : dirs) size += dfs(r + d[0], c + d[1], id);
        return size;
    }

    /**
     * @param grid 0/1 grid (mutated with island IDs)
     * @return     max island area after flipping one 0
     */
    public int largestIsland(int[][] grid) {
        this.grid = grid;
        n = grid.length;
        int max = 0, id = 2;

        for (int r = 0; r < n; r++)
            for (int c = 0; c < n; c++)
                if (grid[r][c] == 1) {
                    int size = dfs(r, c, id);
                    sizes.put(id++, size);
                    max = Math.max(max, size);
                }

        for (int r = 0; r < n; r++)
            for (int c = 0; c < n; c++)
                if (grid[r][c] == 0) {
                    Set<Integer> seen = new HashSet<>();
                    int candidate = 1;

                    for (int[] d : dirs) {
                        int nr = r + d[0], nc = c + d[1];
                        if (nr >= 0 && nr < n && nc >= 0 && nc < n && grid[nr][nc] > 1
                                && seen.add(grid[nr][nc])) {
                            candidate += sizes.get(grid[nr][nc]);
                        }
                    }
                    max = Math.max(max, candidate);
                }
        return max;
    }
}
