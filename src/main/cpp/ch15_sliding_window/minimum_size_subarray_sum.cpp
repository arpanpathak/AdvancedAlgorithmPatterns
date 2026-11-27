#include <vector>

class MinimumSizeSubarraySum {
public:
    /**
     * @param target minimum sum required
     * @param nums   positive integers
     * @return       minimum window length with sum >= target, or 0
     */
    int minSubArrayLen(int target, std::vector<int>& nums) {
        int start = 0, sum = 0, minLen = INT_MAX;

        for (int i = 0; i < (int)nums.size(); i++) {
            sum += nums[i];                            // expand

            while (sum >= target) {                    // valid: record and shrink
                minLen = std::min(minLen, i - start + 1);
                sum -= nums[start++];                  // shrink
            }
        }

        return minLen == INT_MAX ? 0 : minLen;
    }
};
