import java.util.*;

public class ShortestBridge {
    private int[][] dirs = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};
    private Queue<int[]> queue = new LinkedList<>();

    private void dfs(int[][] grid, int x, int y) {
        int n = grid.length;
        if (x < 0 || y < 0 || x >= n || y >= n || grid[x][y] != 1) return;

        grid[x][y] = 2;
        queue.offer(new int[]{x, y});

        for (int[] d : dirs) dfs(grid, x + d[0], y + d[1]);
    }

    /**
     * @param grid 0/1 grid with two islands
     * @return     min water cells to flip
     */
    public int shortestBridge(int[][] grid) {
        int n = grid.length;

        outer:
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++)
                if (grid[i][j] == 1) { dfs(grid, i, j); break outer; }

        int distance = 0;

        while (!queue.isEmpty()) {
            int size = queue.size();

            for (int s = 0; s < size; s++) {
                int[] cell = queue.poll();

                for (int[] d : dirs) {
                    int nx = cell[0] + d[0], ny = cell[1] + d[1];
                    if (nx < 0 || ny < 0 || nx >= n || ny >= n) continue;

                    if (grid[nx][ny] == 1) return distance;
                    if (grid[nx][ny] == 0) {
                        grid[nx][ny] = 2;
                        queue.offer(new int[]{nx, ny});
                    }
                }
            }
            distance++;
        }

        return -1;
    }
}
