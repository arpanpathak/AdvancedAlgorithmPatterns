#include <vector>

class CombinationSum {
    void dfs(int start, int remaining, std::vector<int>& cur,
             std::vector<int>& candidates, std::vector<std::vector<int>>& result) {
        if (remaining == 0) { result.push_back(cur); return; }     // valid combination
        if (remaining < 0 || start >= (int)candidates.size()) return;

        cur.push_back(candidates[start]);
        dfs(start, remaining - candidates[start], cur, candidates, result);   // include: same index
        cur.pop_back();
        dfs(start + 1, remaining, cur, candidates, result);                   // exclude: next index
    }

public:
    /**
     * @param candidates distinct positive numbers (unlimited use each)
     * @param target     sum to reach
     * @return           all combinations summing to target
     */
    std::vector<std::vector<int>> combinationSum(std::vector<int>& candidates, int target) {
        std::vector<std::vector<int>> result;
        std::vector<int> cur;
        dfs(0, target, cur, candidates, result);
        return result;
    }
};
