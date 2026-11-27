import java.util.Arrays;

public class MinimumCostToMergeStones {
    private int[] prefix;
    private int[][][] memo;
    private int k;

    /**
     * @param stones the number of stones in each pile (in order)
     * @param k      exactly k consecutive piles must be merged at each step
     * @return       the minimum total merge cost, or -1 if impossible
     */
    public int mergeStones(int[] stones, int k) {
        int n = stones.length;
        if ((n - 1) % (k - 1) != 0) return -1;            // parity check

        prefix = new int[n + 1];

        for (int i = 0; i < n; i++) prefix[i + 1] = prefix[i] + stones[i];
        memo = new int[n][n][k + 1];

        for (int[][] a : memo) for (int[] b : a) Arrays.fill(b, -1);
        this.k = k;
        return solve(0, n - 1, 1);
    }

    /**
     * @param i start index of the range
     * @param j end index of the range (inclusive)
     * @param m target pile count for this range
     * @return  min cost to reduce stones[i..j] to m piles
     */
    private int solve(int i, int j, int m) {
        if (memo[i][j][m] != -1) return memo[i][j][m];
        if (i == j) return m == 1 ? 0 : Integer.MAX_VALUE;

        int best = Integer.MAX_VALUE;
        if (m == 1) {
            int sub = solve(i, j, k);
            if (sub != Integer.MAX_VALUE) best = sub + (prefix[j + 1] - prefix[i]);
        } else {
            for (int p = i; p < j; p += k - 1) {           // step by k-1: divisibility
                int left = solve(i, p, 1);
                int right = solve(p + 1, j, m - 1);
                if (left != Integer.MAX_VALUE && right != Integer.MAX_VALUE) {
                    best = Math.min(best, left + right);
                }
            }
        }

        return memo[i][j][m] = best;
    }
}
