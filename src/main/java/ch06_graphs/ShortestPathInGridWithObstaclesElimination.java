import java.util.*;

public class ShortestPathInGridWithObstaclesElimination {
    private static class State {
        int r, c, steps, k;
        State(int r, int c, int steps, int k) { this.r = r; this.c = c; this.steps = steps; this.k = k; }
    }

    /**
     * @param grid 0/1 grid
     * @param k    max obstacle eliminations
     * @return     shortest path length or -1
     */
    public int shortestPath(int[][] grid, int k) {
        int rows = grid.length, cols = grid[0].length;
        int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        int[][] visited = new int[rows][cols];

        for (int[] row : visited) Arrays.fill(row, -1);

        Queue<State> queue = new LinkedList<>();
        queue.offer(new State(0, 0, 0, k));
        visited[0][0] = k;

        while (!queue.isEmpty()) {
            State s = queue.poll();

            if (s.r == rows - 1 && s.c == cols - 1) return s.steps;

            for (int[] d : dirs) {
                int nr = s.r + d[0], nc = s.c + d[1];
                if (nr < 0 || nc < 0 || nr >= rows || nc >= cols) continue;

                int nk = s.k - grid[nr][nc];
                if (nk >= 0 && nk > visited[nr][nc]) {
                    visited[nr][nc] = nk;
                    queue.offer(new State(nr, nc, s.steps + 1, nk));
                }
            }
        }

        return -1;
    }
}
