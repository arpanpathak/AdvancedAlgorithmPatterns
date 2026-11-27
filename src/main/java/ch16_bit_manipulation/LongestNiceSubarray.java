public class LongestNiceSubarray {
    /**
     * @param nums input array
     * @return     longest nice subarray
     */
    public int longestNiceSubarray(int[] nums) {
        int left = 0, mask = 0, best = 0;

        for (int right = 0; right < nums.length; right++) {
            while ((mask & nums[right]) != 0) {
                mask ^= nums[left];
                left++;
            }

            mask |= nums[right];
            best = Math.max(best, right - left + 1);
        }

        return best;
    }
}
