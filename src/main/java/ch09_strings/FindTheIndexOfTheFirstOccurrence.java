public class FindTheIndexOfTheFirstOccurrence {
    /**
     * @param haystack the string to search in
     * @param needle   the pattern to find
     * @return         first index of needle in haystack, or -1
     */
    public int strStr(String haystack, String needle) {
        if (needle.isEmpty()) return 0;
        if (haystack.length() < needle.length()) return -1;

        int base = 26;
        long mod = 1_000_000_007L;
        int m = needle.length();
        long target = 0, window = 0, power = 1;

        for (int i = 0; i < m; i++) {
            target = (target * base + charValue(needle.charAt(i))) % mod;
            window = (window * base + charValue(haystack.charAt(i))) % mod;
            if (i < m - 1) power = power * base % mod;
        }

        if (window == target && matches(haystack, needle, 0)) return 0;

        for (int i = m; i < haystack.length(); i++) {
            window = (window - charValue(haystack.charAt(i - m)) * power % mod + mod) % mod;
            window = (window * base + charValue(haystack.charAt(i))) % mod;

            int start = i - m + 1;
            if (window == target && matches(haystack, needle, start)) return start;
        }

        return -1;
    }

    private int charValue(char c) { return c - 'a'; }

    private boolean matches(String haystack, String needle, int start) {
        for (int j = 0; j < needle.length(); j++) {
            if (haystack.charAt(start + j) != needle.charAt(j)) return false;
        }

        return true;
    }
}
