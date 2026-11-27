#include <algorithm>
#include <climits>

class BinaryTreeMaximumPathSum {
    int ans = INT_MIN;

    /**
     * @param node current subtree root
     * @return     best straight-up path sum ending at node (for the parent)
     */
    int getMaxPathSum(TreeNode* node) {
        if (node == nullptr) return 0;

        int left = getMaxPathSum(node->left);
        int right = getMaxPathSum(node->right);

        int currentMax = std::max(std::max(left, right) + node->val, node->val);
        int maxSoFar = std::max(currentMax, left + right + node->val);
        ans = std::max(maxSoFar, ans);

        return currentMax;
    }

public:
    /**
     * @param root the root of the binary tree
     * @return     the maximum sum over all paths in the tree
     */
    int maxPathSum(TreeNode* root) {
        getMaxPathSum(root);
        return ans;
    }
};
