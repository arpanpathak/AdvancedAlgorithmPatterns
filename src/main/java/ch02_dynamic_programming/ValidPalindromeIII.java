public class ValidPalindromeIII {
    private int[][] memo;

    private int lps(String s, int i, int j) {
        if (i > j) return 0;
        if (i == j) return 1;
        if (memo[i][j] != 0) return memo[i][j];

        if (s.charAt(i) == s.charAt(j)) {
            return memo[i][j] = 2 + lps(s, i + 1, j - 1);
        }

        return memo[i][j] = Math.max(lps(s, i + 1, j), lps(s, i, j - 1));
    }

    /**
     * @param s input string
     * @param k max deletions
     * @return  true iff k deletions can make it a palindrome
     */
    public boolean isValidPalindrome(String s, int k) {
        memo = new int[s.length()][s.length()];
        return lps(s, 0, s.length() - 1) >= s.length() - k;
    }
}
