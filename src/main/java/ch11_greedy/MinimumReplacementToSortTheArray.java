public class MinimumReplacementToSortTheArray {
    /**
     * @param nums input array (mutated)
     * @return     min splitting operations
     */
    public long minimumReplacement(int[] nums) {
        long answer = 0;
        int n = nums.length;

        for (int i = n - 2; i >= 0; i--) {
            if (nums[i] <= nums[i + 1]) continue;

            int pieces = (nums[i] + nums[i + 1] - 1) / nums[i + 1];
            answer += pieces - 1;
            nums[i] = nums[i] / pieces;
        }

        return answer;
    }
}
