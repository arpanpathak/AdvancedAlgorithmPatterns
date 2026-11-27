import java.util.*;

public class WallsAndGates {
    /**
     * @param rooms grid: -1 wall, 0 gate, Integer.MAX_VALUE empty room (filled in place)
     */
    public void wallsAndGates(int[][] rooms) {
        int m = rooms.length, n = rooms[0].length;
        int[][] dirs = {{0,1},{0,-1},{1,0},{-1,0}};
        Queue<int[]> queue = new LinkedList<>();

        for (int i = 0; i < m; i++)                          // seed all gates
            for (int j = 0; j < n; j++)
                if (rooms[i][j] == 0) queue.offer(new int[]{i, j});

        while (!queue.isEmpty()) {
            int[] cell = queue.poll();

            for (int[] d : dirs) {
                int nx = cell[0] + d[0], ny = cell[1] + d[1];
                if (nx >= 0 && nx < m && ny >= 0 && ny < n && rooms[nx][ny] == Integer.MAX_VALUE) {
                    rooms[nx][ny] = rooms[cell[0]][cell[1]] + 1;   // nearest gate found
                    queue.offer(new int[]{nx, ny});
                }
            }
        }
    }
}
