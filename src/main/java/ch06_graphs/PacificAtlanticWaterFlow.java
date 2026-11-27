import java.util.*;

public class PacificAtlanticWaterFlow {
    private int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    private boolean[][] bfs(int[][] h, Queue<int[]> starts) {
        int m = h.length, n = h[0].length;
        boolean[][] reach = new boolean[m][n];

        for (int[] s : starts) reach[s[0]][s[1]] = true;

        while (!starts.isEmpty()) {
            int[] cur = starts.poll();

            for (int[] d : dirs) {
                int nr = cur[0] + d[0], nc = cur[1] + d[1];
                if (nr >= 0 && nr < m && nc >= 0 && nc < n &&
                    !reach[nr][nc] && h[nr][nc] >= h[cur[0]][cur[1]]) {
                    reach[nr][nc] = true;
                    starts.offer(new int[]{nr, nc});
                }
            }
        }

        return reach;
    }

    /**
     * @param heights elevation grid
     * @return        cells draining to both oceans
     */
    public List<List<Integer>> pacificAtlantic(int[][] heights) {
        int m = heights.length, n = heights[0].length;

        Queue<int[]> pacificStarts = new LinkedList<>();
        Queue<int[]> atlanticStarts = new LinkedList<>();

        for (int i = 0; i < m; i++) {
            pacificStarts.offer(new int[]{i, 0});
            atlanticStarts.offer(new int[]{i, n - 1});
        }

        for (int j = 0; j < n; j++) {
            pacificStarts.offer(new int[]{0, j});
            atlanticStarts.offer(new int[]{m - 1, j});
        }

        boolean[][] pacific = bfs(heights, pacificStarts);
        boolean[][] atlantic = bfs(heights, atlanticStarts);

        List<List<Integer>> result = new ArrayList<>();

        for (int i = 0; i < m; i++)
            for (int j = 0; j < n; j++)
                if (pacific[i][j] && atlantic[i][j]) result.add(Arrays.asList(i, j));
        return result;
    }
}
