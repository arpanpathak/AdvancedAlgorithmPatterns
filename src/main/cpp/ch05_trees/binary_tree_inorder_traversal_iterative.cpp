#include <vector>
#include <stack>

class BInaryTreeInOrderTraversalIterative {
public:
    /**
     * @param root the root of the binary tree
     * @return     the in-order (left, node, right) node values
     */
    std::vector<int> inorderTraversal(TreeNode* root) {
        std::vector<int> result;
        std::stack<TreeNode*> st;
        TreeNode* current = root;

        while (current != nullptr || !st.empty()) {
            while (current != nullptr) {         // descend the left spine
                st.push(current);
                current = current->left;
            }
            current = st.top();
            st.pop();
            result.push_back(current->val);      // visit
            current = current->right;            // now its right subtree
        }

        return result;
    }
};
