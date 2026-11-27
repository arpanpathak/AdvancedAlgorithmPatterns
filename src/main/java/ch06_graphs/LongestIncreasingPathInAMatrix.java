public class LongestIncreasingPathInAMatrix {
    private int[][] matrix, cache;
    private int m, n;
    private int[][] dirs = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    private int dfs(int i, int j) {
        if (cache[i][j] != 0) return cache[i][j];

        int best = 1;

        for (int[] d : dirs) {
            int ni = i + d[0], nj = j + d[1];

            if (ni >= 0 && nj >= 0 && ni < m && nj < n && matrix[ni][nj] > matrix[i][j]) {
                best = Math.max(best, 1 + dfs(ni, nj));
            }
        }

        return cache[i][j] = best;
    }

    /**
     * @param matrix grid
     * @return       longest increasing path
     */
    public int longestIncreasingPath(int[][] matrix) {
        this.matrix = matrix;
        m = matrix.length;
        n = matrix[0].length;
        cache = new int[m][n];

        int best = 0;

        for (int i = 0; i < m; i++)
            for (int j = 0; j < n; j++)
                best = Math.max(best, dfs(i, j));
        return best;
    }
}
