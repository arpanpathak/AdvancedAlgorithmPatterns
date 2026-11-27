#include <unordered_map>
#include <unordered_set>
#include <vector>

class AllNodesDistanceK {
    std::unordered_map<TreeNode*, TreeNode*> parent;

    void build(TreeNode* node, TreeNode* par) {
        if (!node) return;
        parent[node] = par;
        build(node->left, node);
        build(node->right, node);
    }

    void collect(TreeNode* node, int k, std::unordered_set<TreeNode*>& visited, std::vector<int>& result) {
        if (!node || visited.count(node)) return;
        visited.insert(node);

        if (k == 0) { result.push_back(node->val); return; }
        collect(node->left, k - 1, visited, result);
        collect(node->right, k - 1, visited, result);
        collect(parent[node], k - 1, visited, result);
    }

public:
    /**
     * @param root   tree root
     * @param target the center node
     * @param k      target distance
     * @return       values of nodes at distance k from target
     */
    std::vector<int> distanceK(TreeNode* root, TreeNode* target, int k) {
        build(root, nullptr);

        std::vector<int> result;
        std::unordered_set<TreeNode*> visited;
        collect(target, k, visited, result);
        return result;
    }
};
