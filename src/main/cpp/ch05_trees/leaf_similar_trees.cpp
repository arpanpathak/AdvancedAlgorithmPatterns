#include <vector>

class LeafSimilarTrees {
    void dfs(TreeNode* node, std::vector<int>& leaves) {
        if (!node) return;
        if (!node->left && !node->right) leaves.push_back(node->val);
        dfs(node->left, leaves);
        dfs(node->right, leaves);
    }

public:
    /**
     * @param root1 first tree
     * @param root2 second tree
     * @return      true iff leaf sequences match
     */
    bool leafSimilar(TreeNode* root1, TreeNode* root2) {
        std::vector<int> a, b;
        dfs(root1, a);
        dfs(root2, b);
        return a == b;
    }
};
