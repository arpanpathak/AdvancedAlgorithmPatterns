#include <vector>

class BinaryTreeRightSideView {
    std::vector<int> rightSide;

    void dfs(TreeNode* node, int level) {
        if (!node) return;
        if (level == (int)rightSide.size()) rightSide.push_back(node->val);   // first visit
        dfs(node->right, level + 1);    // right first
        dfs(node->left, level + 1);
    }

public:
    /**
     * @param root tree root
     * @return     the rightmost value of each level
     */
    std::vector<int> rightSideView(TreeNode* root) {
        dfs(root, 0);
        return rightSide;
    }
};
