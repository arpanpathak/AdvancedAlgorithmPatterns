#include <string>
#include <sstream>
#include <queue>

class Codec {
    /**
     * @param node  current subtree root
     * @param out   string stream being appended to
     */
    void dfs(TreeNode* node, std::ostringstream& out) {
        if (node == nullptr) {
            out << "null,";
            return;
        }
        out << node->val << ",";
        dfs(node->left, out);
        dfs(node->right, out);
    }

public:
    /**
     * @param root the root of the binary tree
     * @return     pre-order string with "null," sentinels for missing children
     */
    std::string serialize(TreeNode* root) {
        std::ostringstream out;
        dfs(root, out);
        return out.str();
    }

    /**
     * @param data the string produced by serialize
     * @return     the reconstructed tree root
     */
    TreeNode* deserialize(std::string data) {
        std::queue<std::string> tokens;
        std::istringstream in(data);
        std::string token;

        while (std::getline(in, token, ',')) tokens.push(token);
        return build(tokens);
    }

    TreeNode* build(std::queue<std::string>& tokens) {
        std::string token = tokens.front();
        tokens.pop();
        if (token == "null") return nullptr;
        TreeNode* node = new TreeNode(std::stoi(token));
        node->left = build(tokens);
        node->right = build(tokens);
        return node;
    }
};
