#include <numeric>
#include <vector>

class FindPivotIndex {
public:
    /**
     * @param nums input array
     * @return     leftmost pivot index, or -1
     */
    int pivotIndex(std::vector<int>& nums) {
        int total = std::accumulate(nums.begin(), nums.end(), 0);

        int prefix = 0;

        for (int i = 0; i < (int)nums.size(); i++) {
            if (prefix == total - prefix - nums[i]) return i;
            prefix += nums[i];
        }

        return -1;
    }
};
