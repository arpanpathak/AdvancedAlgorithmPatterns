import java.util.*;

public class BurstBalloons {
    /**
     * @param nums balloon values
     * @return     max coins from bursting all balloons
     */
    public int maxCoins(int[] nums) {
        int n = nums.length;
        int[] a = new int[n + 2];
        a[0] = a[n + 1] = 1;                       // sentinels

        for (int i = 0; i < n; i++) a[i + 1] = nums[i];

        int[][] dp = new int[n + 2][n + 2];

        for (int len = 1; len <= n; len++) {       // window length
            for (int left = 1; left + len - 1 <= n; left++) {
                int right = left + len - 1;

                for (int k = left; k <= right; k++) {
                    int score = a[left - 1] * a[k] * a[right + 1]
                            + dp[left][k - 1] + dp[k + 1][right];
                    dp[left][right] = Math.max(dp[left][right], score);
                }
            }
        }

        return dp[1][n];
    }
}
