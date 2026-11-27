class BinarySearchTreeToGreaterSumTree {
    int sum = 0;

    void dfs(TreeNode* node) {
        if (!node) return;

        dfs(node->right);
        sum += node->val;
        node->val = sum;
        dfs(node->left);
    }

public:
    /**
     * @param root BST root
     * @return     greater-sum tree root
     */
    TreeNode* bstToGst(TreeNode* root) {
        sum = 0;
        dfs(root);
        return root;
    }
};
