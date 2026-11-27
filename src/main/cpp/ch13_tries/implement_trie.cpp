#include <string>
#include <unordered_map>

class Trie {
    struct Node {
        std::unordered_map<char, Node*> children;
        bool isWord = false;
        ~Node() { for (auto& [c, n] : children) delete n; }
    };

    Node* root = new Node();

    Node* walk(const std::string& s) {
        Node* node = root;

        for (char c : s) {
            if (!node->children.count(c)) return nullptr;
            node = node->children[c];
        }

        return node;
    }

public:
    /** @param word word to insert */
    void insert(std::string word) {
        Node* node = root;

        for (char c : word) {
            if (!node->children.count(c)) node->children[c] = new Node();
            node = node->children[c];
        }
        node->isWord = true;                                 // mark the path as a word
    }

    /**
     * @param word word to look up
     * @return     true iff word was inserted exactly
     */
    bool search(std::string word) {
        Node* node = walk(word);
        return node && node->isWord;                         // exists as a word
    }

    /**
     * @param prefix prefix to test
     * @return      true iff some inserted word starts with prefix
     */
    bool startsWith(std::string prefix) {
        return walk(prefix) != nullptr;                      // path exists; no isWord needed
    }
};
