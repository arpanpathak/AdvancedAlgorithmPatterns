#include <map>
#include <string>
#include <vector>

class SearchSuggestionSystem {
    struct Node {
        std::map<char, Node*> children;                    // sorted: lexicographic order
        bool isWord = false;
    };

    Node* root = new Node();

    void insert(const std::string& word) {
        Node* node = root;

        for (char c : word) {
            if (!node->children.count(c)) node->children[c] = new Node();
            node = node->children[c];
        }
        node->isWord = true;
    }

    void collect(Node* node, const std::string& prefix, std::vector<std::string>& out) {
        if (node->isWord) out.push_back(prefix);            // this path is a word
        for (auto& [ch, child] : node->children) {
            collect(child, prefix + ch, out);
        }
    }

    std::vector<std::string> search(const std::string& prefix) {
        Node* node = root;

        for (char c : prefix) {
            if (!node->children.count(c)) return {};
            node = node->children[c];
        }
        std::vector<std::string> out;
        collect(node, prefix, out);                         // subtree DFS
        return out;
    }

public:
    /**
     * @param products   product catalog
     * @param searchWord typed character by character
     * @return           top-3 lexicographic matches for each prefix of searchWord
     */
    std::vector<std::vector<std::string>> suggestedProducts(std::vector<std::string>& products,
                                                            std::string searchWord) {
        for (auto& p : products) insert(p);

        std::vector<std::vector<std::string>> result;
        std::string prefix;

        for (char c : searchWord) {
            prefix += c;
            auto all = search(prefix);
            if (all.size() > 3) all.resize(3);              // top 3
            result.push_back(all);
        }

        return result;
    }
};
