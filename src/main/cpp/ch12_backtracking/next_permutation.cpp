#include <algorithm>
#include <vector>

class NextPermutation {
public:
    /**
     * @param nums array to advance to its next permutation (in place)
     */
    void nextPermutation(std::vector<int>& nums) {
        int pivot = -1;

        for (int i = nums.size() - 2; i >= 0; i--) {         // find the rightmost ascent
            if (nums[i] < nums[i + 1]) { pivot = i; break; }
        }

        if (pivot < 0) {                                     // maximal: wrap
            std::reverse(nums.begin(), nums.end());
            return;
        }

        int swapIdx = nums.size() - 1;

        while (nums[swapIdx] <= nums[pivot]) swapIdx--;      // smallest larger element
        std::swap(nums[pivot], nums[swapIdx]);

        std::reverse(nums.begin() + pivot + 1, nums.end());  // suffix ascending
    }
};
