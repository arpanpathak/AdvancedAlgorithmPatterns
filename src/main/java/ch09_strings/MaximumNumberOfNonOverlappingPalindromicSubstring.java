public class MaximumNumberOfNonOverlappingPalindromicSubstring {
    public int maxPalindromes(String s, int k) {
        int count = 0;
        int n = s.length();
        int lastEnd = -1;

        for (int i = 0; i < n; i++) {
            int oddEnd = expandFromCenter(s, i, i, k, lastEnd);
            int evenEnd = expandFromCenter(s, i, i + 1, k, lastEnd);

            int endPos;
            if (oddEnd != -1 && evenEnd != -1) {
                endPos = Math.min(oddEnd, evenEnd);
            } else if (oddEnd != -1) {
                endPos = oddEnd;
            } else {
                endPos = evenEnd;
            }

            if (endPos != -1) {
                count++;
                lastEnd = endPos;
            }
        }

        return count;
    }

    private int expandFromCenter(String s, int left, int right, int k, int lastEnd) {
        int l = left;
        int r = right;
        int n = s.length();

        while (l >= 0 && l > lastEnd && r < n && s.charAt(l) == s.charAt(r)) {
            if (r - l + 1 >= k) {
                return r;
            }
            l--;
            r++;
        }

        return -1;
    }
}
