import java.util.ArrayDeque;
import java.util.Queue;

public class ShortestPathInBinaryMatrix {
    private static final int[][] DIRECTIONS = {
        {-1, 0}, {1, 0}, {0, -1}, {0, 1},
        {-1, -1}, {-1, 1}, {1, -1}, {1, 1}
    };

    public int shortestPathBinaryMatrix(int[][] grid) {
        int n = grid.length;
        int m = grid[0].length;

        if (grid[0][0] == 1 || grid[n - 1][m - 1] == 1) {
            return -1;
        }

        Queue<int[]> queue = new ArrayDeque<>();
        grid[0][0] = 2;
        queue.offer(new int[]{0, 0, 1});

        while (!queue.isEmpty()) {
            int[] curr = queue.poll();
            int row = curr[0];
            int col = curr[1];
            int dist = curr[2];

            if (row == n - 1 && col == m - 1) {
                return dist;
            }

            for (int[] dir : DIRECTIONS) {
                int nr = row + dir[0];
                int nc = col + dir[1];
                if (nr < 0 || nr >= n || nc < 0 || nc >= m || grid[nr][nc] != 0) {
                    continue;
                }

                grid[nr][nc] = 2;
                queue.offer(new int[]{nr, nc, dist + 1});
            }
        }

        return -1;
    }
}
