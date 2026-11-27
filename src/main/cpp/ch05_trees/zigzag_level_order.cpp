#include <deque>
#include <queue>
#include <vector>

class BinaryTreeZigzagLevelOrderTraversal {
public:
    /**
     * @param root tree root
     * @return     zigzag level-order values
     */
    std::vector<std::vector<int>> zigzagLevelOrder(TreeNode* root) {
        std::vector<std::vector<int>> result;
        if (!root) return result;

        std::queue<TreeNode*> queue;
        queue.push(root);
        bool leftToRight = true;

        while (!queue.empty()) {
            std::size_t size = queue.size();
            std::deque<int> level;

            for (std::size_t i = 0; i < size; i++) {
                TreeNode* node = queue.front();
                queue.pop();

                if (leftToRight) level.push_back(node->val);
                else level.push_front(node->val);

                if (node->left) queue.push(node->left);
                if (node->right) queue.push(node->right);
            }
            leftToRight = !leftToRight;
            result.emplace_back(level.begin(), level.end());
        }

        return result;
    }
};
