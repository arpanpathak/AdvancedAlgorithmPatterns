public class MaximumLengthOfConcatenatedString {
    private int best = 0;

    private void backtrack(String[] arr, int index, int mask, int length) {
        if (index == arr.length) {
            best = Math.max(best, length);
            return;
        }

        backtrack(arr, index + 1, mask, length);

        int m = 0;
        boolean ok = true;

        for (char c : arr[index].toCharArray()) {
            int bit = 1 << (c - 'a');
            if ((m & bit) != 0) { ok = false; break; }
            m |= bit;
        }

        if (ok && (mask & m) == 0) {
            backtrack(arr, index + 1, mask | m, length + arr[index].length());
        }
    }

    /**
     * @param arr strings
     * @return    longest unique-char concatenation
     */
    public int maxLength(List<String> arr) {
        best = 0;
        backtrack(arr.toArray(new String[0]), 0, 0, 0);
        return best;
    }
}
