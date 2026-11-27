#include <unordered_map>
#include <vector>

class ConstructBinaryTreeFromPreorderAndInorder {
    std::unordered_map<int, int> index;
    int rootIdx = 0;

    TreeNode* build(const std::vector<int>& pre, int left, int right) {
        if (left > right) return nullptr;                  // empty range: no subtree

        int rootVal = pre[rootIdx++];                      // next preorder value is this root
        auto* node = new TreeNode(rootVal);
        int mid = index[rootVal];
        node->left = build(pre, left, mid - 1);            // left subtree range
        node->right = build(pre, mid + 1, right);          // right subtree range
        return node;
    }

public:
    /**
     * @param preorder preorder traversal (roots first)
     * @param inorder  inorder traversal (left, root, right)
     * @return         the rebuilt tree
     */
    TreeNode* buildTree(std::vector<int>& preorder, std::vector<int>& inorder) {
        for (int i = 0; i < (int)inorder.size(); i++) index[inorder[i]] = i;
        return build(preorder, 0, inorder.size() - 1);
    }
};
