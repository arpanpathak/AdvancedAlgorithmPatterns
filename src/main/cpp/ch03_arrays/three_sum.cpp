#include <vector>
#include <algorithm>

class ThreeSum {
public:
    /**
     * @param nums the input array (may contain duplicates)
     * @return     all distinct triples summing to zero
     */
    std::vector<std::vector<int>> threeSum(std::vector<int>& nums) {
        std::sort(nums.begin(), nums.end());
        std::vector<std::vector<int>> result;

        for (int i = 0; i < (int)nums.size(); i++) {
            if (i > 0 && nums[i] == nums[i - 1]) continue;   // skip duplicate pivots
            int start = i + 1, end = (int)nums.size() - 1;

            while (start < end) {
                int sum = nums[i] + nums[start] + nums[end];
                if (sum == 0) {
                    result.push_back({nums[i], nums[start], nums[end]});

                    while (start < end && nums[start] == nums[start + 1]) start++;
                    while (start < end && nums[end] == nums[end - 1]) end--;
                    start++;
                    end--;
                } else if (sum > 0) {
                    end--;
                } else {
                    start++;
                }
            }
        }

        return result;
    }
};
