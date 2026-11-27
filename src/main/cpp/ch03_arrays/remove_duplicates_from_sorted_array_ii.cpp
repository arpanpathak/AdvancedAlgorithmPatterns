#include <vector>

class RemoveDuplicatesFromSortedArrayII {
public:
    /**
     * @param nums sorted array (mutated)
     * @return     new length with <= 2 of each value
     */
    int removeDuplicates(std::vector<int>& nums) {
        int index = 0, count = 1;

        for (int i = 1; i < (int)nums.size(); i++) {
            count = nums[i] == nums[i - 1] ? count + 1 : 1;

            if (count <= 2) nums[++index] = nums[i];
        }

        return index + 1;
    }
};
