public class MinimumSizeSubarraySum {
    /**
     * @param target minimum sum required
     * @param nums   positive integers
     * @return       minimum window length with sum >= target, or 0
     */
    public int minSubArrayLen(int target, int[] nums) {
        int start = 0, sum = 0, minLen = Integer.MAX_VALUE;

        for (int i = 0; i < nums.length; i++) {
            sum += nums[i];                            // expand

            while (sum >= target) {                    // valid: record and shrink
                minLen = Math.min(minLen, i - start + 1);
                sum -= nums[start++];                  // shrink
            }
        }

        return minLen == Integer.MAX_VALUE ? 0 : minLen;
    }
}
