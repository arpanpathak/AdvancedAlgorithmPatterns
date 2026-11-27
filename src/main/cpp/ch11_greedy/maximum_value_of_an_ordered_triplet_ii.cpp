#include <vector>
#include <algorithm>

class MaximumValueOfAnOrderedTripletII {
public:
    /**
     * @param nums input array
     * @return     max (nums[i] - nums[j]) * nums[k]
     */
    long long maximumTripletValue(std::vector<int>& nums) {
        long long best = 0, maxValue = 0, maxDiff = 0;

        for (int k : nums) {
            best = std::max(best, maxDiff * k);

            maxDiff = std::max(maxDiff, maxValue - k);
            maxValue = std::max(maxValue, (long long)k);
        }

        return best;
    }
};
