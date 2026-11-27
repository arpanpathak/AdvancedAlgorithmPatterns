import java.util.*;

public class EqualRowAndColumnPairs {
    /**
     * @param grid n x n grid
     * @return     count of equal row/column pairs
     */
    public int equalPairs(int[][] grid) {
        int n = grid.length;
        Map<List<Integer>, Integer> rows = new HashMap<>();

        for (int[] row : grid) {
            List<Integer> key = new ArrayList<>();

            for (int v : row) key.add(v);
            rows.put(key, rows.getOrDefault(key, 0) + 1);
        }

        int count = 0;

        for (int c = 0; c < n; c++) {
            List<Integer> col = new ArrayList<>();

            for (int r = 0; r < n; r++) col.add(grid[r][c]);
            count += rows.getOrDefault(col, 0);
        }

        return count;
    }
}
