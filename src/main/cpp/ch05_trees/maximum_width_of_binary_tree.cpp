#include <algorithm>
#include <cstdint>
#include <queue>
#include <utility>

class MaximumWidthOfBinaryTree {
public:
    int widthOfBinaryTree(TreeNode* root) {
        if (root == nullptr) return 0;

        std::queue<std::pair<TreeNode*, uint64_t>> q;
        q.push({root, 0});
        uint64_t maxWidth = 0;

        while (!q.empty()) {
            size_t size = q.size();
            uint64_t left = q.front().second;
            uint64_t right = left;

            for (size_t i = 0; i < size; i++) {
                auto [node, idx] = q.front();
                q.pop();
                right = idx;
                uint64_t normalized = idx - left;

                if (node->left != nullptr) {
                    q.push({node->left, 2 * normalized + 1});
                }
                if (node->right != nullptr) {
                    q.push({node->right, 2 * normalized + 2});
                }
            }

            maxWidth = std::max(maxWidth, right - left + 1);
        }

        return static_cast<int>(maxWidth);
    }
};
