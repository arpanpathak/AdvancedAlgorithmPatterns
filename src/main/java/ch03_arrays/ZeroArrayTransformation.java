public class ZeroArrayTransformation {
    /**
     * @param nums    target array
     * @param queries [l, r] decrement ranges
     * @return        true iff nums can be zeroed
     */
    public boolean isZeroArray(int[] nums, int[][] queries) {
        int n = nums.length;
        int[] diff = new int[n + 1];

        for (int[] q : queries) {
            diff[q[0]]++;
            if (q[1] + 1 < n) diff[q[1] + 1]--;
        }

        int total = 0;

        for (int i = 0; i < n; i++) {
            total += diff[i];
            if (total < nums[i]) return false;
        }

        return true;
    }
}
