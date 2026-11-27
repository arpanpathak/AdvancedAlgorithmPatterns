#include <algorithm>
#include <unordered_set>
#include <vector>

class MaximumSumOfDistinctSubarraysWithLengthK {
public:
    long long maximumSubarraySum(const std::vector<int>& nums, int k) {
        if (static_cast<int>(nums.size()) < k) {
            return 0;
        }

        std::unordered_set<int> window;
        long long windowSum = 0;
        long long maxSum = 0;
        int windowStart = 0;

        for (int i = 0; i < static_cast<int>(nums.size()); i++) {
            while (window.count(nums[i]) || static_cast<int>(window.size()) == k) {
                window.erase(nums[windowStart]);
                windowSum -= nums[windowStart++];
            }

            windowSum += nums[i];
            window.insert(nums[i]);

            if (static_cast<int>(window.size()) == k) {
                maxSum = std::max(maxSum, windowSum);
            }
        }

        return maxSum;
    }
};
