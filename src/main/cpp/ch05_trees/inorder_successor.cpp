class InorderSuccessorInBST {
public:
    /**
     * @param root BST root
     * @param p    target node
     * @return     inorder successor of p
     */
    TreeNode* inorderSuccessor(TreeNode* root, TreeNode* p) {
        TreeNode* successor = nullptr;

        while (root) {
            if (p->val < root->val) {
                successor = root;
                root = root->left;
            } else {
                root = root->right;
            }
        }

        return successor;
    }
};
