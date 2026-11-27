#include <utility>

class RecoverBinarySearchTree {
    TreeNode* first = nullptr;
    TreeNode* second = nullptr;
    TreeNode* prev = nullptr;

    void dfs(TreeNode* node) {
        if (!node) return;

        dfs(node->left);

        if (prev && prev->val > node->val) {
            if (!first) first = prev;   // first misplaced node
            second = node;              // second misplaced node
        }
        prev = node;

        dfs(node->right);
    }

public:
    /**
     * @param root BST root with exactly two swapped nodes
     */
    void recoverTree(TreeNode* root) {
        dfs(root);
        std::swap(first->val, second->val);
    }
};
