#include <unordered_map>
#include <string>
#include <vector>

class TargetSum {
    std::unordered_map<std::string, int> memo;

    int ways(std::vector<int>& nums, int target, int i, int sum) {
        std::string key = std::to_string(i) + " " + std::to_string(sum);
        if (memo.count(key)) return memo[key];
        if (i == (int)nums.size()) return sum == target ? 1 : 0;

        int count = ways(nums, target, i + 1, sum + nums[i])
                  + ways(nums, target, i + 1, sum - nums[i]);
        return memo[key] = count;
    }

public:
    /**
     * @param nums   input values
     * @param target target expression sum
     * @return       number of +/- assignments reaching target
     */
    int findTargetSumWays(std::vector<int>& nums, int target) {
        return ways(nums, target, 0, 0);
    }
};
