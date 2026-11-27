#include <cmath>

class ClosestBinarySearchTreeValue {
public:
    int closestValue(TreeNode* root, double target) {
        int closest = root->val;
        TreeNode* current = root;

        while (current != nullptr) {
            int val = current->val;
            double currDist = std::abs(val - target);
            double bestDist = std::abs(closest - target);

            if (currDist < bestDist || (currDist == bestDist && val < closest)) {
                closest = val;
            }

            current = (target < val) ? current->left : current->right;
        }

        return closest;
    }
};
