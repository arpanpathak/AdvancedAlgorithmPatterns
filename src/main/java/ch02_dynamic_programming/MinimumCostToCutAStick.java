import java.util.Arrays;

public class MinimumCostToCutAStick {
    private int[] points;
    private int[][] memo;

    /**
     * @param n    the length of the stick
     * @param cuts the positions where cuts must be made (any order)
     * @return     the minimum total cost to make all cuts
     */
    public int minCost(int n, int[] cuts) {
        int[] sorted = cuts.clone();
        Arrays.sort(sorted);
        points = new int[sorted.length + 2];
        points[0] = 0;
        System.arraycopy(sorted, 0, points, 1, sorted.length);
        points[points.length - 1] = n;

        memo = new int[points.length][points.length];

        for (int[] row : memo) Arrays.fill(row, -1);
        return solve(0, points.length - 1);
    }

    /**
     * @param left  index of the left boundary cut-point
     * @param right index of the right boundary cut-point
     * @return      minimum cost to fully cut the segment (points[left], points[right])
     */
    private int solve(int left, int right) {
        if (memo[left][right] != -1) return memo[left][right];
        if (left + 1 >= right) return 0;
        int best = Integer.MAX_VALUE;

        for (int k = left + 1; k < right; k++) {
            best = Math.min(best,
                (points[right] - points[left]) + solve(left, k) + solve(k, right));
        }

        return memo[left][right] = best;
    }
}
