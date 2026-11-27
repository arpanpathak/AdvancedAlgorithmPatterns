public class LongestPalindromicSubstring {
    private int lo = 0, maxLen = 0;

    /**
     * @param s input string
     * @return  a longest palindromic substring
     */
    public String longestPalindrome(String s) {
        if (s.length() < 2) return s;

        for (int i = 0; i < s.length(); i++) {
            expand(s, i, i);         // odd length: center is s[i]
            expand(s, i, i + 1);     // even length: center between s[i], s[i+1]
        }

        return s.substring(lo, lo + maxLen);
    }

    private void expand(String s, int left, int right) {
        while (left >= 0 && right < s.length() && s.charAt(left) == s.charAt(right)) {
            left--;
            right++;
        }
        if (right - left - 1 > maxLen) {          // length of the palindrome found
            maxLen = right - left - 1;
            lo = left + 1;
        }
    }
}
