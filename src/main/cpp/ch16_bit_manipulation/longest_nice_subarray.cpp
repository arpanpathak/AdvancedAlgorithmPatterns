#include <vector>
#include <algorithm>

class LongestNiceSubarray {
public:
    /**
     * @param nums input array
     * @return     longest nice subarray
     */
    int longestNiceSubarray(std::vector<int>& nums) {
        int left = 0, mask = 0, best = 0;

        for (int right = 0; right < (int)nums.size(); right++) {
            while ((mask & nums[right]) != 0) {
                mask ^= nums[left];
                left++;
            }

            mask |= nums[right];
            best = std::max(best, right - left + 1);
        }

        return best;
    }
};
