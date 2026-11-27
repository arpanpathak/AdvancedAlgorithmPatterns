public class MaximumSubarray {
    /**
     * @param nums input array (may be negative)
     * @return     max sum of a contiguous subarray
     */
    public int maxSubArray(int[] nums) {
        int bestEnding = nums[0], best = nums[0];

        for (int i = 1; i < nums.length; i++) {
            bestEnding = Math.max(nums[i], bestEnding + nums[i]);   // carry or restart
            best = Math.max(best, bestEnding);
        }

        return best;
    }
}
