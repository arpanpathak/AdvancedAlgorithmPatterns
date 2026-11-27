import java.util.*;

public class ShortestDistanceFromAllBuildings {
    private static final int[][] DIRS = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};

    /**
     * @param grid 0/1/2 grid
     * @return      min total distance or -1
     */
    public int shortestDistance(int[][] grid) {
        int rows = grid.length, cols = grid[0].length;
        int[][] total = new int[rows][cols];
        int marker = 0, buildings = 0;

        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] == 1) {
                    buildings++;
                    Queue<int[]> queue = new LinkedList<>();
                    queue.offer(new int[]{r, c});
                    int dist = 1;

                    while (!queue.isEmpty()) {
                        for (int i = 0; i < queue.size(); i++) {
                            int[] cur = queue.poll();

                            for (int[] d : DIRS) {
                                int nr = cur[0] + d[0], nc = cur[1] + d[1];

                                if (nr >= 0 && nc >= 0 && nr < rows && nc < cols
                                        && grid[nr][nc] == marker) {
                                    grid[nr][nc] = marker - 1;
                                    total[nr][nc] += dist;
                                    queue.offer(new int[]{nr, nc});
                                }
                            }
                        }
                        dist++;
                    }
                    marker--;
                }
            }
        }

        int best = Integer.MAX_VALUE;

        for (int r = 0; r < rows; r++)
            for (int c = 0; c < cols; c++)
                if (grid[r][c] == marker) best = Math.min(best, total[r][c]);

        return best == Integer.MAX_VALUE ? -1 : best;
    }
}
