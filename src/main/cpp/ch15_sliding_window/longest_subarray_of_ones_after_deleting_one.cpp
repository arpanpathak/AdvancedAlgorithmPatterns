#include <vector>
#include <algorithm>

class LongestSubarrayOfOnesAfterDeletingOneElement {
public:
    /**
     * @param nums binary array
     * @return     longest subarray of 1s after deleting one element
     */
    int longestSubarray(std::vector<int>& nums) {
        int zeros = 0, start = 0, best = 0;

        for (int i = 0; i < (int)nums.size(); i++) {
            zeros += 1 - nums[i];

            while (zeros > 1) {
                zeros -= 1 - nums[start++];
            }

            best = std::max(best, i - start);
        }

        return best;
    }
};
