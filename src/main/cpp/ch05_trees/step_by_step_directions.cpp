#include <algorithm>
#include <string>

class StepByStepDirections {
    TreeNode* findNode(TreeNode* root, int key) {
        if (!root || root->val == key) return root;
        TreeNode* left = findNode(root->left, key);
        return left ? left : findNode(root->right, key);
    }

    TreeNode* lca(TreeNode* root, TreeNode* p, TreeNode* q) {
        if (!root || root == p || root == q) return root;

        TreeNode* left = lca(root->left, p, q);
        TreeNode* right = lca(root->right, p, q);

        if (left && right) return root;
        return left ? left : right;
    }

    bool walk(TreeNode* node, TreeNode* target, std::string& sb, bool up) {
        if (!node) return false;
        if (node == target) return true;

        if (walk(node->left, target, sb, up)) { sb += up ? 'U' : 'L'; return true; }
        if (walk(node->right, target, sb, up)) { sb += up ? 'U' : 'R'; return true; }
        return false;
    }

public:
    /**
     * @param root       tree root
     * @param startValue start node value
     * @param destValue  destination node value
     * @return           U/L/R directions
     */
    std::string getDirections(TreeNode* root, int startValue, int destValue) {
        TreeNode* start = findNode(root, startValue);
        TreeNode* dest = findNode(root, destValue);
        TreeNode* ancestor = lca(root, start, dest);

        std::string up, down;
        walk(ancestor, start, up, true);
        walk(ancestor, dest, down, false);

        std::reverse(down.begin(), down.end());
        return up + down;
    }
};
