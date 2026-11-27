#include <vector>
#include <algorithm>

class MaximumProductSubarray {
public:
    /**
     * @param nums the integer array (may contain negatives and zeros)
     * @return     the maximum product of any contiguous non-empty subarray
     */
    int maxProduct(const std::vector<int>& nums) {
        int maxEnd = nums[0], minEnd = nums[0], result = nums[0];

        for (int i = 1; i < (int)nums.size(); i++) {
            int x = nums[i];
            int newMax = std::max({x, maxEnd * x, minEnd * x});
            int newMin = std::min({x, maxEnd * x, minEnd * x});
            maxEnd = newMax;
            minEnd = newMin;
            result = std::max(result, maxEnd);
        }

        return result;
    }
};
