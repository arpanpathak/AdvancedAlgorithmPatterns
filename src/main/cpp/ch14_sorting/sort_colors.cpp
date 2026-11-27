#include <vector>

class SortColors {
public:
    /**
     * @param nums array of 0s, 1s, 2s (sorted in place, one pass)
     */
    void sortColors(std::vector<int>& nums) {
        int low = 0, high = nums.size() - 1, i = 0;

        while (i <= high) {
            if (nums[i] == 0) {
                std::swap(nums[i++], nums[low++]);   // move the 0 into the left region
            } else if (nums[i] == 1) {
                i++;                                 // already home
            } else {
                std::swap(nums[i], nums[high--]);    // move the 2 right; i stays
            }
        }
    }
};
