#include <queue>
#include <vector>

class AverageOfLevelsInBinaryTree {
public:
    std::vector<double> averageOfLevels(TreeNode* root) {
        std::vector<double> result;
        if (root == nullptr) return result;

        std::queue<TreeNode*> q;
        q.push(root);

        while (!q.empty()) {
            size_t size = q.size();
            double sum = 0.0;

            for (size_t i = 0; i < size; i++) {
                TreeNode* node = q.front();
                q.pop();
                sum += static_cast<double>(node->val);

                if (node->left != nullptr) q.push(node->left);
                if (node->right != nullptr) q.push(node->right);
            }

            result.push_back(sum / static_cast<double>(size));
        }

        return result;
    }
};
