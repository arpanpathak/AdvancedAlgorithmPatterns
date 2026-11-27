#include <vector>
#include <algorithm>

class MaximumSubarray {
public:
    /**
     * @param nums input array (may be negative)
     * @return     max sum of a contiguous subarray
     */
    int maxSubArray(std::vector<int>& nums) {
        int bestEnding = nums[0], best = nums[0];

        for (int i = 1; i < (int)nums.size(); i++) {
            bestEnding = std::max(nums[i], bestEnding + nums[i]);   // carry or restart
            best = std::max(best, bestEnding);
        }

        return best;
    }
};
