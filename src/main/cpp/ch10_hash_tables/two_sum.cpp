#include <unordered_map>
#include <vector>

class TwoSum {
public:
    /**
     * @param nums   array of integers (exactly one solution exists)
     * @param target desired sum
     * @return       indices of the two elements summing to target
     */
    std::vector<int> twoSum(std::vector<int>& nums, int target) {
        std::unordered_map<int, int> seen;               // value -> index

        for (int i = 0; i < (int)nums.size(); i++) {
            int complement = target - nums[i];
            if (seen.count(complement)) {
                return {seen[complement], i};
            }
            seen[nums[i]] = i;
        }

        return {};
    }
};
