#include <vector>
#include <algorithm>

class HouseRobberIII {
    std::vector<int> dfs(TreeNode* node) {
        if (!node) return {0, 0};

        auto left = dfs(node->left);
        auto right = dfs(node->right);

        int rob = node->val + left[1] + right[1];
        int skip = std::max(left[0], left[1]) + std::max(right[0], right[1]);

        return {rob, skip};
    }

public:
    /**
     * @param root tree root
     * @return     max loot
     */
    int rob(TreeNode* root) {
        auto result = dfs(root);
        return std::max(result[0], result[1]);
    }
};
