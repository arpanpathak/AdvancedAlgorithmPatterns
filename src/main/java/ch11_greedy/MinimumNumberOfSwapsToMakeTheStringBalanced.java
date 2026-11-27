public class MinimumNumberOfSwapsToMakeTheStringBalanced {
    /**
     * @param s bracket string
     * @return   min swaps
     */
    public int minSwaps(String s) {
        int imbalance = 0, maxImbalance = 0;

        for (char c : s.toCharArray()) {
            if (c == '[') imbalance--;
            else imbalance++;

            maxImbalance = Math.max(maxImbalance, imbalance);
        }

        return (maxImbalance + 1) / 2;
    }
}
