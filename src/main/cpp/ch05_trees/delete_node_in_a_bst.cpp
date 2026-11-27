class DeleteNodeInABST {
    int minValue(TreeNode* node) {
        while (node->left) node = node->left;
        return node->val;
    }

public:
    /**
     * @param root BST root
     * @param key  value to delete
     * @return     new root
     */
    TreeNode* deleteNode(TreeNode* root, int key) {
        if (!root) return nullptr;

        if (key < root->val) { root->left = deleteNode(root->left, key); return root; }
        if (key > root->val) { root->right = deleteNode(root->right, key); return root; }

        if (!root->left) return root->right;
        if (!root->right) return root->left;

        root->val = minValue(root->right);                  // successor
        root->right = deleteNode(root->right, root->val);   // delete the successor
        return root;
    }
};
