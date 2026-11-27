class DiameterOfBinaryTree {
    int max = 0;

    int height(TreeNode* node) {
        if (!node) return -1;                           // edge-based height: null = -1

        int left = height(node->left);
        int right = height(node->right);

        max = std::max(max, 2 + left + right);          // path through this node
        return 1 + std::max(left, right);               // this node's height for the parent
    }

public:
    /**
     * @param root tree root
     * @return     longest path between any two nodes (in edges)
     */
    int diameterOfBinaryTree(TreeNode* root) {
        height(root);
        return max;
    }
};
