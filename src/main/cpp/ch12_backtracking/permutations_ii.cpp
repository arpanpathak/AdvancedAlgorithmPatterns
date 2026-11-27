#include <set>
#include <vector>

class PermutationsII {
    std::vector<std::vector<int>> result;

    void backtrack(std::vector<int>& nums, int index) {
        if (index == (int)nums.size()) {
            result.push_back(nums);
            return;
        }

        std::set<int> seen;                              // values already placed at this slot

        for (int i = index; i < (int)nums.size(); i++) {
            if (seen.count(nums[i])) continue;           // duplicate subtree
            seen.insert(nums[i]);

            std::swap(nums[index], nums[i]);
            backtrack(nums, index + 1);
            std::swap(nums[index], nums[i]);             // undo
        }
    }

public:
    /**
     * @param nums array with possible duplicates
     * @return     all unique permutations
     */
    std::vector<std::vector<int>> permuteUnique(std::vector<int>& nums) {
        backtrack(nums, 0);
        return result;
    }
};
