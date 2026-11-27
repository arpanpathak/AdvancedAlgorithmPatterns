#include <stack>

class BSTIterator {
    std::stack<TreeNode*> stack;

    void pushLeft(TreeNode* node) {
        while (node) {
            stack.push(node);
            node = node->left;
        }
    }

public:
    BSTIterator(TreeNode* root) { pushLeft(root); }

    /**
     * @return the next smallest value
     */
    int next() {
        TreeNode* node = stack.top(); stack.pop();
        pushLeft(node->right);          // the right subtree's left spine
        return node->val;
    }

    /**
     * @return true iff a next value exists
     */
    bool hasNext() {
        return !stack.empty();
    }
};
