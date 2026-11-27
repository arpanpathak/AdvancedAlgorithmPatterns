#include <vector>

class PartitionToKEqualSumSubsets {
    bool backtrack(int start, int sum, int remaining, int target,
                   std::vector<bool>& used, std::vector<int>& nums) {
        if (remaining == 0) return true;
        if (sum == target) return backtrack(0, 0, remaining - 1, target, used, nums);  // complete

        for (int i = start; i < (int)nums.size(); i++) {
            if (!used[i] && sum + nums[i] <= target) {
                used[i] = true;
                if (backtrack(i + 1, sum + nums[i], remaining, target, used, nums)) return true;
                used[i] = false;                     // undo
            }
        }

        return false;
    }

public:
    /**
     * @param nums input array
     * @param k    number of equal-sum subsets
     * @return     true iff nums partitions into k equal-sum subsets
     */
    bool canPartitionKSubsets(std::vector<int>& nums, int k) {
        int total = 0;

        for (int x : nums) total += x;
        if (total % k != 0) return false;            // equal sums need an integer target

        std::vector<bool> used(nums.size(), false);
        return backtrack(0, 0, k, total / k, used, nums);
    }
};
