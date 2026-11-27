#include <sstream>
#include <string>
#include <vector>

struct Node {
    int val;
    std::vector<Node*> children;
    explicit Node(int v) : val(v) {}
};

class Codec {
    void dfs(const Node* node, std::string& out) const {
        if (!out.empty()) out.push_back(',');
        out += std::to_string(node->val) + ':' + std::to_string(node->children.size());

        for (const Node* child : node->children) {
            dfs(child, out);
        }
    }

    Node* parse(const std::vector<std::string>& tokens, std::size_t& idx) const {
        if (idx >= tokens.size()) return nullptr;

        const std::string& token = tokens[idx++];
        std::size_t sep = token.find(':');
        int val = std::stoi(token.substr(0, sep));
        int count = std::stoi(token.substr(sep + 1));

        Node* node = new Node(val);
        node->children.reserve(count);

        for (int i = 0; i < count; ++i) {
            node->children.push_back(parse(tokens, idx));
        }

        return node;
    }

public:
    /**
     * @param root n-ary tree root
     * @return     "val:count,val:count,..." preorder encoding
     */
    std::string serialize(const Node* root) const {
        if (!root) return "";
        std::string out;
        dfs(root, out);
        return out;
    }

    /**
     * @param data serialized string
     * @return     reconstructed n-ary tree
     */
    Node* deserialize(const std::string& data) const {
        if (data.empty()) return nullptr;

        std::vector<std::string> tokens;
        std::stringstream ss(data);
        std::string item;

        while (std::getline(ss, item, ',')) {
            tokens.push_back(item);
        }

        std::size_t idx = 0;
        return parse(tokens, idx);
    }
};
