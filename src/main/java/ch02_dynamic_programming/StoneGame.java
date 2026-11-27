import java.util.*;

public class StoneGame {
    private int[] piles;
    private int[][] memo;

    private int solve(int i, int j) {
        if (i > j) return 0;
        if (memo[i][j] != 0) return memo[i][j];

        return memo[i][j] = Math.max(
            piles[i] - solve(i + 1, j),
            piles[j] - solve(i, j - 1));
    }

    /**
     * @param piles stone piles
     * @return     true iff the first player can win
     */
    public boolean stoneGame(int[] piles) {
        this.piles = piles;
        memo = new int[piles.length][piles.length];
        return solve(0, piles.length - 1) > 0;
    }
}
