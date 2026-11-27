#include <vector>
#include <queue>
#include <algorithm>

class BinaryTreeLevelOrderTraversalII {
public:
    /**
     * @param root tree root
     * @return     bottom-up level order
     */
    std::vector<std::vector<int>> levelOrderBottom(TreeNode* root) {
        std::vector<std::vector<int>> result;
        if (!root) return result;

        std::queue<TreeNode*> queue;
        queue.push(root);

        while (!queue.empty()) {
            int size = queue.size();
            std::vector<int> level;

            for (int i = 0; i < size; i++) {
                TreeNode* node = queue.front(); queue.pop();
                level.push_back(node->val);

                if (node->left) queue.push(node->left);
                if (node->right) queue.push(node->right);
            }
            result.push_back(level);
        }

        std::reverse(result.begin(), result.end());
        return result;
    }
};
