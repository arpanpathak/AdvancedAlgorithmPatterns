class PathSum {
public:
    /**
     * @param root      tree root
     * @param targetSum target sum
     * @return          true iff a root-to-leaf path sums to it
     */
    bool hasPathSum(TreeNode* root, int targetSum) {
        if (!root) return false;
        if (!root->left && !root->right) return targetSum == root->val;

        return hasPathSum(root->left, targetSum - root->val)
            || hasPathSum(root->right, targetSum - root->val);
    }
};
