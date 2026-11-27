import java.util.ArrayDeque;
import java.util.Queue;

public class MaximumNumberOfFishInAGrid {
    private static final int[][] DIRECTIONS = {{1, 0}, {0, 1}, {-1, 0}, {0, -1}};

    public int findMaxFish(int[][] grid) {
        int rows = grid.length;
        int cols = grid[0].length;
        int maxFish = 0;

        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] > 0) {
                    maxFish = Math.max(maxFish, bfs(grid, r, c));
                }
            }
        }

        return maxFish;
    }

    private int bfs(int[][] grid, int startRow, int startCol) {
        int rows = grid.length;
        int cols = grid[0].length;
        Queue<int[]> queue = new ArrayDeque<>();

        int totalFish = grid[startRow][startCol];
        grid[startRow][startCol] = 0;
        queue.offer(new int[]{startRow, startCol});

        while (!queue.isEmpty()) {
            int[] cell = queue.poll();
            int r = cell[0];
            int c = cell[1];

            for (int[] dir : DIRECTIONS) {
                int nr = r + dir[0];
                int nc = c + dir[1];
                if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && grid[nr][nc] > 0) {
                    totalFish += grid[nr][nc];
                    grid[nr][nc] = 0;
                    queue.offer(new int[]{nr, nc});
                }
            }
        }

        return totalFish;
    }
}
