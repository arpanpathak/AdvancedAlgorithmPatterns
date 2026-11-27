#include <algorithm>

class LongestUnivaluePath {
    int best = 0;

    int dfs(TreeNode* node) {
        if (!node) return 0;

        int left = dfs(node->left);
        int right = dfs(node->right);

        int cl = node->left && node->left->val == node->val ? left + 1 : 0;
        int cr = node->right && node->right->val == node->val ? right + 1 : 0;

        best = std::max(best, cl + cr);        // bend through current node
        return std::max(cl, cr);               // straight chain upward
    }

public:
    /**
     * @param root tree root
     * @return     length of the longest univalue path (in edges)
     */
    int longestUnivaluePath(TreeNode* root) {
        best = 0;
        dfs(root);
        return best;
    }
};
