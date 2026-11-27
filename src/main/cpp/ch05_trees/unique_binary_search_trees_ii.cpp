#include <vector>

class UniqueBinarySearchTreesII {
    std::vector<TreeNode*> construct(int start, int end) {
        std::vector<TreeNode*> result;

        if (start > end) { result.push_back(nullptr); return result; }

        for (int root = start; root <= end; root++) {
            for (TreeNode* left : construct(start, root - 1)) {
                for (TreeNode* right : construct(root + 1, end)) {
                    TreeNode* node = new TreeNode(root);
                    node->left = left;
                    node->right = right;
                    result.push_back(node);
                }
            }
        }

        return result;
    }

public:
    /**
     * @param n node count
     * @return  all BSTs with nodes 1..n
     */
    std::vector<TreeNode*> generateTrees(int n) {
        if (n == 0) return {};
        return construct(1, n);
    }
};
