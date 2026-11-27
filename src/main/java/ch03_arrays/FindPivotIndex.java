public class FindPivotIndex {
    /**
     * @param nums input array
     * @return     leftmost pivot index, or -1
     */
    public int pivotIndex(int[] nums) {
        int total = 0;

        for (int v : nums) total += v;

        int prefix = 0;

        for (int i = 0; i < nums.length; i++) {
            if (prefix == total - prefix - nums[i]) return i;
            prefix += nums[i];
        }

        return -1;
    }
}
