#include <algorithm>
#include <vector>

class BoundaryOfBinaryTree {
    void addLeftBoundary(TreeNode* node, std::vector<int>& result) {
        TreeNode* current = node;

        while (current != nullptr) {
            if (current->left != nullptr || current->right != nullptr) {
                result.push_back(current->val);
            }
            current = (current->left != nullptr) ? current->left : current->right;
        }
    }

    void addLeaves(TreeNode* node, std::vector<int>& result, bool isRoot) {
        if (node == nullptr) return;
        if (node->left == nullptr && node->right == nullptr && !isRoot) {
            result.push_back(node->val);
            return;
        }
        addLeaves(node->left, result, false);
        addLeaves(node->right, result, false);
    }

    void addRightBoundary(TreeNode* node, std::vector<int>& result) {
        TreeNode* current = node;

        while (current != nullptr) {
            if (current->left != nullptr || current->right != nullptr) {
                result.push_back(current->val);
            }
            current = (current->right != nullptr) ? current->right : current->left;
        }
    }

public:
    std::vector<int> boundaryOfBinaryTree(TreeNode* root) {
        std::vector<int> result;
        if (root == nullptr) return result;

        result.push_back(root->val);
        addLeftBoundary(root->left, result);
        addLeaves(root, result, true);

        std::vector<int> rightBoundary;
        addRightBoundary(root->right, rightBoundary);
        std::reverse(rightBoundary.begin(), rightBoundary.end());
        result.insert(result.end(), rightBoundary.begin(), rightBoundary.end());

        return result;
    }
};
