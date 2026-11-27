class CountNodesEqualToAverage {
    int count = 0;

    std::pair<int, int> dfs(TreeNode* node) {
        if (!node) return {0, 0};

        auto [ls, lc] = dfs(node->left);
        auto [rs, rc] = dfs(node->right);

        int sum = node->val + ls + rs;
        int size = 1 + lc + rc;

        if (node->val == sum / size) count++;
        return {sum, size};
    }

public:
    /**
     * @param root tree root
     * @return     count of nodes equal to their subtree average
     */
    int averageOfSubtree(TreeNode* root) {
        count = 0;
        dfs(root);
        return count;
    }
};
