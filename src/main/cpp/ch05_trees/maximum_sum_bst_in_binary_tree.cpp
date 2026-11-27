#include <algorithm>
#include <limits>

class MaximumSumBSTInBinaryTree {
    struct Result {
        bool isBst;
        int sum;
        int minVal;
        int maxVal;
    };

    int maxSum = 0;

    Result dfs(TreeNode* node) {
        if (node == nullptr) {
            return {true, 0, std::numeric_limits<int>::max(), std::numeric_limits<int>::min()};
        }

        Result left = dfs(node->left);
        Result right = dfs(node->right);

        if (left.isBst && right.isBst && node->val > left.maxVal && node->val < right.minVal) {
            int sum = node->val + left.sum + right.sum;
            maxSum = std::max(maxSum, sum);
            return {
                true,
                sum,
                std::min(node->val, left.minVal),
                std::max(node->val, right.maxVal)
            };
        }

        return {false, 0, 0, 0};
    }

public:
    int maxSumBST(TreeNode* root) {
        maxSum = 0;
        dfs(root);
        return maxSum;
    }
};
