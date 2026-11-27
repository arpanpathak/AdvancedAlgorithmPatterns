public class MaximumProductSubarray {
    /**
     * @param nums the integer array (may contain negatives and zeros)
     * @return     the maximum product of any contiguous non-empty subarray
     */
    public int maxProduct(int[] nums) {
        int maxEnd = nums[0], minEnd = nums[0], result = nums[0];

        for (int i = 1; i < nums.length; i++) {
            int x = nums[i];
            int newMax = Math.max(x, Math.max(maxEnd * x, minEnd * x));
            int newMin = Math.min(x, Math.min(maxEnd * x, minEnd * x));
            maxEnd = newMax;
            minEnd = newMin;
            result = Math.max(result, maxEnd);
        }

        return result;
    }
}
