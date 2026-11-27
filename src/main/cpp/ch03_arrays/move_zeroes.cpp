#include <vector>

class MoveZeroes {
public:
    /**
     * @param nums the array to modify in place
     *             (mutated so all zeros are moved to the end)
     */
    void moveZeroes(std::vector<int>& nums) {
        int write = 0;

        for (int read = 0; read < (int)nums.size(); read++) {
            if (nums[read] != 0) {
                nums[write++] = nums[read];
            }
        }

        while (write < (int)nums.size()) {
            nums[write++] = 0;
        }
    }
};
