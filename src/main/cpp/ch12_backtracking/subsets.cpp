#include <vector>

class Subsets {
    void backtrack(int start, std::vector<int>& nums, std::vector<int>& cur,
                   std::vector<std::vector<int>>& result) {
        result.push_back(cur);                       // record this node: it IS a subset

        for (int i = start; i < (int)nums.size(); i++) {
            cur.push_back(nums[i]);                  // include nums[i]
            backtrack(i + 1, nums, cur, result);
            cur.pop_back();                          // undo
        }
    }

public:
    /**
     * @param nums array of distinct integers
     * @return     every subset of nums (the power set)
     */
    std::vector<std::vector<int>> subsets(std::vector<int>& nums) {
        std::vector<std::vector<int>> result;
        std::vector<int> cur;
        backtrack(0, nums, cur, result);
        return result;
    }
};
