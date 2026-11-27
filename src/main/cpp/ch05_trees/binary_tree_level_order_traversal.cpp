#include <vector>
#include <queue>

class BinaryTreeLevelOrderTraversal {
public:
    /**
     * @param root the root of the binary tree
     * @return     the node values grouped by level, top to bottom
     */
    std::vector<std::vector<int>> levelOrder(TreeNode* root) {
        std::vector<std::vector<int>> result;
        if (!root) return result;

        std::queue<TreeNode*> q;
        q.push(root);

        while (!q.empty()) {
            int size = (int)q.size();                // fence
            std::vector<int> level;

            for (int i = 0; i < size; i++) {
                TreeNode* node = q.front();
                q.pop();
                level.push_back(node->val);
                if (node->left) q.push(node->left);
                if (node->right) q.push(node->right);
            }
            result.push_back(level);
        }

        return result;
    }
};
