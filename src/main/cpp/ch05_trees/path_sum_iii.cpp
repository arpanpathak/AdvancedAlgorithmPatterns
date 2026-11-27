#include <unordered_map>

class PathSumIII {
    int dfs(TreeNode* node, long sum, int target, std::unordered_map<long, int>& prefix) {
        if (!node) return 0;

        sum += node->val;
        int count = prefix[sum - target];                  // paths ending here with sum == target

        prefix[sum]++;
        count += dfs(node->left, sum, target, prefix) + dfs(node->right, sum, target, prefix);
        prefix[sum]--;                                     // restore for siblings
        return count;
    }

public:
    /**
     * @param root      tree root
     * @param targetSum target path sum
     * @return          number of downward paths summing to targetSum
     */
    int pathSum(TreeNode* root, int targetSum) {
        std::unordered_map<long, int> prefix{{0L, 1}};     // empty prefix
        return dfs(root, 0L, targetSum, prefix);
    }
};
