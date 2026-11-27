public class FindTheIndexOfTheFirstOccurrenceKmp {
    /**
     * @param haystack the string to search in
     * @param needle   the pattern to find
     * @return         first index of needle in haystack, or -1
     */
    public int strStr(String haystack, String needle) {
        if (needle.isEmpty()) return 0;

        int[] lps = buildLPS(needle);
        int i = 0, j = 0;

        while (i < haystack.length()) {
            if (haystack.charAt(i) == needle.charAt(j)) { i++; j++; }
            else if (j > 0) j = lps[j - 1];              // fall back
            else i++;                                    // mismatch at the start

            if (j == needle.length()) return i - j;      // pattern found
        }

        return -1;
    }

    private int[] buildLPS(String needle) {
        int[] lps = new int[needle.length()];
        int i = 0, j = 1;

        while (j < needle.length()) {
            if (needle.charAt(j) == needle.charAt(i)) lps[j++] = ++i;
            else if (i != 0) i = lps[i - 1];
            else lps[j++] = 0;
        }

        return lps;
    }
}
