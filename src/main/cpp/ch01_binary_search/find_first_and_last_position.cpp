#include <vector>

class FindFirstAndLastPosition {
public:
    /**
     * @param nums   the sorted array (may contain duplicates)
     * @param target the value whose range of occurrences to find
     * @return       {firstIndex, lastIndex}, or {-1, -1} if target is absent
     */
    std::vector<int> searchRange(const std::vector<int>& nums, int target) {
        std::vector<int> result = {-1, -1};
        result[0] = binarySearch(nums, target, true);
        if (result[0] == -1) return result;
        result[1] = binarySearch(nums, target, false);
        return result;
    }

private:
    /**
     * @param nums      the sorted array
     * @param target    the value to locate
     * @param findFirst true for leftmost occurrence, false for rightmost
     * @return          the requested boundary index, or -1 if absent
     */
    int binarySearch(const std::vector<int>& nums, int target, bool findFirst) {
        int left = 0, right = (int)nums.size() - 1, result = -1;

        while (left <= right) {
            int mid = left + (right - left) / 2;
            if (nums[mid] == target) {
                result = mid;
                if (findFirst) right = mid - 1;
                else           left = mid + 1;
            } else if (nums[mid] < target) {
                left = mid + 1;
            } else {
                right = mid - 1;
            }
        }

        return result;
    }
};
