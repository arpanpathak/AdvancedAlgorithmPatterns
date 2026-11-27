public class PartitionToKEqualSumSubsets {
    /**
     * @param nums input array
     * @param k    number of equal-sum subsets
     * @return     true iff nums partitions into k equal-sum subsets
     */
    public boolean canPartitionKSubsets(int[] nums, int k) {
        int total = 0;

        for (int x : nums) total += x;
        if (total % k != 0) return false;            // equal sums need an integer target

        int target = total / k;
        boolean[] used = new boolean[nums.length];

        return backtrack(0, 0, k, target, used, nums);
    }

    private boolean backtrack(int start, int sum, int remaining,
                              int target, boolean[] used, int[] nums) {
        if (remaining == 0) return true;
        if (sum == target) return backtrack(0, 0, remaining - 1, target, used, nums);  // complete

        for (int i = start; i < nums.length; i++) {
            if (!used[i] && sum + nums[i] <= target) {
                used[i] = true;
                if (backtrack(i + 1, sum + nums[i], remaining, target, used, nums)) return true;
                used[i] = false;                     // undo
            }
        }

        return false;
    }
}
