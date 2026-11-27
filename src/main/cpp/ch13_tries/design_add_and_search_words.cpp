#include <string>
#include <unordered_map>

class WordDictionary {
    struct Node {
        std::unordered_map<char, Node*> children;
        bool isEnd = false;
    };

    Node* root = new Node();

    bool dfs(int index, const std::string& word, Node* node) {
        if (index == (int)word.size()) return node->isEnd;  // whole pattern consumed

        char c = word[index];
        if (c == '.') {                                     // wildcard: branch
            for (auto& [ch, child] : node->children) {
                if (dfs(index + 1, word, child)) return true;
            }

            return false;
        }
        if (!node->children.count(c)) return false;
        return dfs(index + 1, word, node->children[c]);     // normal character: walk
    }

public:
    /** @param word word to add (lowercase) */
    void addWord(std::string word) {
        Node* node = root;

        for (char c : word) {
            if (!node->children.count(c)) node->children[c] = new Node();
            node = node->children[c];
        }
        node->isEnd = true;
    }

    /**
     * @param word pattern to match ('.' matches any letter)
     * @return     true iff some added word matches the pattern
     */
    bool search(std::string word) {
        return dfs(0, word, root);
    }
};
