public class LargestTimeForGivenDigits {
    private int[] digits = new int[4];
    private boolean[] used = new boolean[4];
    private String best = "";

    private void backtrack(String cur) {
        if (cur.length() == 4) {
            int h = Integer.parseInt(cur.substring(0, 2));
            int m = Integer.parseInt(cur.substring(2, 4));

            if (h <= 23 && m <= 59 && cur.compareTo(best) > 0) best = cur;
            return;
        }

        for (int i = 0; i < 4; i++) {
            if (!used[i]) {
                used[i] = true;
                backtrack(cur + digits[i]);
                used[i] = false;
            }
        }
    }

    /**
     * @param arr four digits
     * @return    largest valid HH:MM or ""
     */
    public String largestTimeFromDigits(int[] arr) {
        digits = arr.clone();
        used = new boolean[4];
        best = "";
        backtrack("");
        return best;
    }
}
