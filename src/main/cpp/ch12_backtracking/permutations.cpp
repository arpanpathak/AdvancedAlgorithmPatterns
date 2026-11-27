#include <vector>

class Permutations {
    void backtrack(int start, std::vector<int>& nums, std::vector<std::vector<int>>& result) {
        if (start == (int)nums.size() - 1) {               // one element left: complete
            result.push_back(nums);
            return;
        }

        for (int i = start; i < (int)nums.size(); i++) {
            std::swap(nums[start], nums[i]);               // choose for position start
            backtrack(start + 1, nums, result);            // fix the rest
            std::swap(nums[start], nums[i]);               // swap back: undo
        }
    }

public:
    /**
     * @param nums array of distinct integers
     * @return     every permutation of nums
     */
    std::vector<std::vector<int>> permute(std::vector<int>& nums) {
        std::vector<std::vector<int>> result;
        backtrack(0, nums, result);
        return result;
    }
};
