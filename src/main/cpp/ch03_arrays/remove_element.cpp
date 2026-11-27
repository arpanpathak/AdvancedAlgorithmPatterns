#include <vector>

class RemoveElement {
public:
    /**
     * @param nums array (mutated)
     * @param val  value to remove
     * @return     new length
     */
    int removeElement(std::vector<int>& nums, int val) {
        int i = 0;

        for (int j = 0; j < (int)nums.size(); j++) {
            if (nums[j] != val) nums[i++] = nums[j];
        }

        return i;
    }
};
