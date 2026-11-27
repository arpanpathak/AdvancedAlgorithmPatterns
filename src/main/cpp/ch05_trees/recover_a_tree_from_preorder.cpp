#include <cctype>
#include <string>

class RecoverATreeFromPreorder {
    std::string s;
    int index = 0;

    TreeNode* build(int depth) {
        if (index >= static_cast<int>(s.size())) return nullptr;

        int dashes = 0;

        while (index < static_cast<int>(s.size()) && s[index] == '-') { dashes++; index++; }

        if (dashes != depth) {
            index -= dashes;                    // rewind
            return nullptr;
        }

        int value = 0;

        while (index < static_cast<int>(s.size()) && std::isdigit(static_cast<unsigned char>(s[index]))) {
            value = value * 10 + (s[index++] - '0');
        }

        TreeNode* node = new TreeNode(value);
        node->left = build(depth + 1);
        node->right = build(depth + 1);
        return node;
    }

public:
    /**
     * @param traversal preorder-with-dashes string
     * @return          the rebuilt tree root
     */
    TreeNode* recoverFromPreorder(std::string traversal) {
        s = std::move(traversal);
        index = 0;
        return build(0);
    }
};
