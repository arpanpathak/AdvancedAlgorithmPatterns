#include <vector>
#include <cstdlib>

class SquaresOfASortedArray {
public:
    /**
     * @param nums sorted array (may have negatives)
     * @return     sorted squares
     */
    std::vector<int> sortedSquares(std::vector<int>& nums) {
        std::vector<int> result(nums.size());
        int left = 0, right = nums.size() - 1, index = nums.size() - 1;

        while (left <= right) {
            if (std::abs(nums[left]) > std::abs(nums[right])) {
                result[index--] = nums[left] * nums[left];
                left++;
            } else {
                result[index--] = nums[right] * nums[right];
                right--;
            }
        }

        return result;
    }
};
