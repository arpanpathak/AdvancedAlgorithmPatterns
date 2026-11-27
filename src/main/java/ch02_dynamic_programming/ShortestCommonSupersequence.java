public class ShortestCommonSupersequence {
    /**
     * @param X first string
     * @param Y second string
     * @return  shortest common supersequence
     */
    public String shortestCommonSupersequence(String X, String Y) {
        int m = X.length(), n = Y.length();
        int[][] dp = new int[m + 1][n + 1];

        for (int i = 1; i <= m; i++)
            for (int j = 1; j <= n; j++)
                dp[i][j] = X.charAt(i - 1) == Y.charAt(j - 1)
                    ? dp[i - 1][j - 1] + 1 : Math.max(dp[i - 1][j], dp[i][j - 1]);

        StringBuilder scs = new StringBuilder();
        int i = m, j = n;

        while (i > 0 && j > 0) {
            if (X.charAt(i - 1) == Y.charAt(j - 1)) { scs.append(X.charAt(i - 1)); i--; j--; }
            else if (dp[i - 1][j] > dp[i][j - 1]) { scs.append(X.charAt(i - 1)); i--; }
            else { scs.append(Y.charAt(j - 1)); j--; }
        }

        while (i > 0) scs.append(X.charAt(--i));
        while (j > 0) scs.append(Y.charAt(--j));

        return scs.reverse().toString();
    }
}
