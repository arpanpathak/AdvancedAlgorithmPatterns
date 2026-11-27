public class UniqueSubstringWithEqualDigitFrequency {
    /**
     * @param s digit string
     * @return  count of distinct balanced substrings
     */
    public int equalDigitFrequency(String s) {
        int n = s.length();
        int[][] prefix = new int[n + 1][10];

        for (int i = 1; i <= n; i++) {
            System.arraycopy(prefix[i - 1], 0, prefix[i], 0, 10);
            prefix[i][s.charAt(i - 1) - '0']++;
        }

        Set<String> result = new HashSet<>();

        for (int start = 0; start < n; start++) {
            for (int end = start; end < n; end++) {
                int[] counts = new int[10];

                for (int d = 0; d < 10; d++) {
                    counts[d] = prefix[end + 1][d] - prefix[start][d];
                }

                int freq = -1;
                boolean ok = true;

                for (int count : counts) {
                    if (count > 0) {
                        if (freq == -1) freq = count;
                        else if (freq != count) { ok = false; break; }
                    }
                }
                if (ok && freq != -1) result.add(s.substring(start, end + 1));
            }
        }

        return result.size();
    }
}
