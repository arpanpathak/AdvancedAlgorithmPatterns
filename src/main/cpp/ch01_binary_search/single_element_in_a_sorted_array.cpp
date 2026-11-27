#include <vector>

class SingleElementInSortedArray {
public:
    /**
     * @param nums the sorted array where every value repeats twice except one
     * @return     the value that appears exactly once
     */
    int singleNonDuplicate(const std::vector<int>& nums) {
        int low = 0, high = (int)nums.size() - 1;

        while (low < high) {
            int mid = low + (high - low) / 2;
            if (mid % 2 == 1) mid--;
            if (nums[mid] == nums[mid + 1]) low = mid + 2;
            else high = mid;
        }

        return nums[low];
    }
};
