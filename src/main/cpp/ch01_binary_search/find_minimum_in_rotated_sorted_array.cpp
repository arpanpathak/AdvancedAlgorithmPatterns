#include <vector>

class FindMinimumInRotatedSortedArray {
public:
    /**
     * @param nums the rotated sorted array (distinct values)
     * @return     the minimum element
     */
    int findMin(const std::vector<int>& nums) {
        int left = 0, right = (int)nums.size() - 1;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (nums[mid] > nums[right]) {
                left = mid + 1;
            } else {
                right = mid;
            }
        }

        return nums[left];
    }
};
