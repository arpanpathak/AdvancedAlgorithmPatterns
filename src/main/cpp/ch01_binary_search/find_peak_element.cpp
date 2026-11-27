#include <vector>

class FindPeakElement {
public:
    /**
     * @param nums the input array (boundaries count as -infinity)
     * @return     the index of any peak element
     */
    int findPeakElement(const std::vector<int>& nums) {
        int left = 0, right = (int)nums.size() - 1;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (nums[mid] > nums[mid + 1]) right = mid;
            else left = mid + 1;
        }

        return left;
    }
};
