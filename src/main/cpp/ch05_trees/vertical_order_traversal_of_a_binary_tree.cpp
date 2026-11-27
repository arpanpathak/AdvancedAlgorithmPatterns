#include <algorithm>
#include <queue>
#include <tuple>
#include <unordered_map>
#include <utility>
#include <vector>

class VerticalOrderTraversalOfABinaryTree {
public:
    std::vector<std::vector<int>> verticalTraversal(TreeNode* root) {
        std::vector<std::vector<int>> result;
        if (root == nullptr) return result;

        std::unordered_map<int, std::vector<std::pair<int, int>>> columnTable;
        int minCol = 0;
        int maxCol = 0;

        std::queue<std::tuple<TreeNode*, int, int>> q;
        q.push({root, 0, 0});

        while (!q.empty()) {
            auto [node, row, col] = q.front();
            q.pop();

            columnTable[col].push_back({row, node->val});
            minCol = std::min(minCol, col);
            maxCol = std::max(maxCol, col);

            if (node->left != nullptr) q.push({node->left, row + 1, col - 1});
            if (node->right != nullptr) q.push({node->right, row + 1, col + 1});
        }

        result.reserve(maxCol - minCol + 1);

        for (int col = minCol; col <= maxCol; col++) {
            auto& items = columnTable[col];
            std::sort(items.begin(), items.end());
            std::vector<int> columnValues;
            columnValues.reserve(items.size());

            for (const auto& [row, val] : items) {
                columnValues.push_back(val);
            }
            result.push_back(std::move(columnValues));
        }

        return result;
    }
};
