#include <vector>

class CombinationSumIII {
    void dfs(int k, int remaining, int start, std::vector<int>& cur,
             std::vector<std::vector<int>>& result) {
        if ((int)cur.size() == k && remaining == 0) {
            result.push_back(cur);
            return;
        }

        for (int i = start; i <= 9; i++) {
            if (remaining - i < 0) break;       // prune: too big
            cur.push_back(i);
            dfs(k, remaining - i, i + 1, cur, result);
            cur.pop_back();                     // undo
        }
    }

public:
    /**
     * @param k how many numbers
     * @param n target sum
     * @return  all k distinct 1..9 numbers summing to n
     */
    std::vector<std::vector<int>> combinationSum3(int k, int n) {
        std::vector<std::vector<int>> result;
        std::vector<int> cur;
        dfs(k, n, 1, cur, result);
        return result;
    }
};
