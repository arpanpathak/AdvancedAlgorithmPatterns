#include <unordered_map>
#include <vector>

class ConstructBinaryTreeFromInorderAndPostorder {
    std::unordered_map<int, int> index;
    int postIdx = 0;

    TreeNode* build(const std::vector<int>& postorder, int left, int right) {
        if (left > right) return nullptr;

        int rootVal = postorder[postIdx--];
        int mid = index[rootVal];

        auto* node = new TreeNode(rootVal);
        node->right = build(postorder, mid + 1, right);
        node->left = build(postorder, left, mid - 1);
        return node;
    }

public:
    TreeNode* buildTree(std::vector<int>& inorder, std::vector<int>& postorder) {
        index.clear();

        for (int i = 0; i < static_cast<int>(inorder.size()); i++) {
            index[inorder[i]] = i;
        }
        postIdx = static_cast<int>(postorder.size()) - 1;
        return build(postorder, 0, static_cast<int>(inorder.size()) - 1);
    }
};
