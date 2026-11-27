#include <vector>

class SearchInsertPosition {
public:
    /**
     * @param nums   the sorted array of distinct integers
     * @param target the value to find or insert
     * @return       the index of target if present, else the index where it would be inserted
     */
    int searchInsert(const std::vector<int>& nums, int target) {
        int start = 0, end = (int)nums.size();      // end is exclusive

        while (start < end) {
            int mid = start + (end - start) / 2;
            if (nums[mid] == target) return mid;
            if (nums[mid] > target) end = mid;
            else start = mid + 1;
        }

        return start;
    }
};
