#include <cstdlib>
#include <algorithm>

class BalancedBinaryTree {
    int height(TreeNode* node) {
        if (!node) return 0;

        int left = height(node->left);
        if (left == -1) return -1;

        int right = height(node->right);
        if (right == -1) return -1;

        if (std::abs(left - right) > 1) return -1;
        return std::max(left, right) + 1;
    }

public:
    /**
     * @param root tree root
     * @return     true iff height-balanced
     */
    bool isBalanced(TreeNode* root) {
        return height(root) != -1;
    }
};
