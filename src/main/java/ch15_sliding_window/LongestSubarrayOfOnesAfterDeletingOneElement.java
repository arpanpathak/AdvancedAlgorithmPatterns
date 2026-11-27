public class LongestSubarrayOfOnesAfterDeletingOneElement {
    /**
     * @param nums binary array
     * @return     longest subarray of 1s after deleting one element
     */
    public int longestSubarray(int[] nums) {
        int zeros = 0, start = 0, best = 0;

        for (int i = 0; i < nums.length; i++) {
            zeros += 1 - nums[i];

            while (zeros > 1) {
                zeros -= 1 - nums[start++];
            }

            best = Math.max(best, i - start);
        }

        return best;
    }
}
