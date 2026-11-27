class SumRootToLeafNumbers {
    int sum = 0;

    void dfs(TreeNode* node, int soFar) {
        if (!node) return;
        int next = soFar * 10 + node->val;

        if (!node->left && !node->right) sum += next;
        else {
            dfs(node->left, next);
            dfs(node->right, next);
        }
    }

public:
    /**
     * @param root tree root
     * @return     sum of all root-to-leaf numbers
     */
    int sumNumbers(TreeNode* root) {
        sum = 0;
        dfs(root, 0);
        return sum;
    }
};
