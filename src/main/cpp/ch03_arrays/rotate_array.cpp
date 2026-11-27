#include <vector>
#include <algorithm>

class RotateArray {
public:
    /**
     * @param nums array to rotate (in place)
     * @param k    steps to rotate right
     */
    void rotate(std::vector<int>& nums, int k) {
        int n = nums.size();
        k %= n;                              // effective shift

        std::reverse(nums.begin(), nums.end());
        std::reverse(nums.begin(), nums.begin() + k);
        std::reverse(nums.begin() + k, nums.end());
    }
};
