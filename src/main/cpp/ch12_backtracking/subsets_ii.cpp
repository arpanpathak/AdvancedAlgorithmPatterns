#include <vector>
#include <algorithm>

class SubsetsII {
public:
    /**
     * @param nums array with possible duplicates
     * @return     all distinct subsets
     */
    std::vector<std::vector<int>> subsetsWithDup(std::vector<int>& nums) {
        std::sort(nums.begin(), nums.end());
        std::vector<std::vector<int>> result;

        std::vector<int> cur;
        std::function<void(int)> backtrack = [&](int start) {
            result.push_back(cur);

            for (int i = start; i < (int)nums.size(); i++) {
                if (i > start && nums[i] == nums[i - 1]) continue;

                cur.push_back(nums[i]);
                backtrack(i + 1);
                cur.pop_back();
            }
        };

        backtrack(0);
        return result;
    }
};
