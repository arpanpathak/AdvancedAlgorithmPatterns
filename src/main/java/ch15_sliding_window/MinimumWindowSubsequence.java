public class MinimumWindowSubsequence {
    /**
     * @param s1 haystack
     * @param s2 needle (subsequence)
     * @return   shortest window or ""
     */
    public String minWindow(String s1, String s2) {
        if (s2.length() > s1.length()) return "";

        int minStart = -1, minLength = Integer.MAX_VALUE;
        int i = 0, j = 0;

        while (i < s1.length()) {
            if (s1.charAt(i) == s2.charAt(j)) {
                j++;

                if (j == s2.length()) {
                    int end = i;
                    j--;

                    while (j >= 0) {
                        if (s1.charAt(i) == s2.charAt(j)) j--;
                        i--;
                    }
                    i++;
                    j = 0;

                    if (end - i + 1 < minLength) {
                        minLength = end - i + 1;
                        minStart = i;
                    }
                }
            }
            i++;
        }

        return minStart == -1 ? "" : s1.substring(minStart, minStart + minLength);
    }
}
