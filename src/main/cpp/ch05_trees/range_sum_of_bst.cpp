class RangeSumOfBST {
    int sum = 0;

    void dfs(TreeNode* node, int low, int high) {
        if (!node) return;

        if (node->val > low) dfs(node->left, low, high);
        if (node->val >= low && node->val <= high) sum += node->val;
        if (node->val < high) dfs(node->right, low, high);
    }

public:
    /**
     * @param root BST root
     * @param low  range lower bound
     * @param high range upper bound
     * @return     sum of values in [low, high]
     */
    int rangeSumBST(TreeNode* root, int low, int high) {
        sum = 0;
        dfs(root, low, high);
        return sum;
    }
};
