import java.util.*;

public class TrappingRainWaterII {
    private record Cell(int height, int r, int c) {}

    /**
     * @param heightMap m x n matrix of ground heights
     * @return          total water volume trapped
     */
    public int trapRainWater(int[][] heightMap) {
        if (heightMap.length == 0 || heightMap[0].length == 0) return 0;

        int rows = heightMap.length, cols = heightMap[0].length;
        boolean[][] visited = new boolean[rows][cols];
        PriorityQueue<Cell> pq = new PriorityQueue<>(Comparator.comparingInt(Cell::height));

        for (int r = 0; r < rows; r++) {                 // seed the boundary
            pq.offer(new Cell(heightMap[r][0], r, 0));
            pq.offer(new Cell(heightMap[r][cols - 1], r, cols - 1));
            visited[r][0] = visited[r][cols - 1] = true;
        }

        for (int c = 1; c < cols - 1; c++) {
            pq.offer(new Cell(heightMap[0][c], 0, c));
            pq.offer(new Cell(heightMap[rows - 1][c], rows - 1, c));
            visited[0][c] = visited[rows - 1][c] = true;
        }

        int water = 0;
        int[] d = {0, 1, 0, -1, 0};

        while (!pq.isEmpty()) {
            Cell cell = pq.poll();                       // the weakest wall now

            for (int i = 0; i < 4; i++) {
                int nr = cell.r() + d[i], nc = cell.c() + d[i + 1];
                if (nr >= 0 && nr < rows && nc >= 0 && nc < cols && !visited[nr][nc]) {
                    visited[nr][nc] = true;
                    water += Math.max(0, cell.height() - heightMap[nr][nc]);
                    pq.offer(new Cell(Math.max(cell.height(), heightMap[nr][nc]), nr, nc));
                }
            }
        }

        return water;
    }
}
