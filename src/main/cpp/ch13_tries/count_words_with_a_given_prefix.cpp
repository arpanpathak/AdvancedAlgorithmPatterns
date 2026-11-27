#include <string>
#include <unordered_map>
#include <vector>

class CountWordsWithAGivenPrefix {
    struct Node {
        std::unordered_map<char, Node*> children;
        int prefixCount = 0;                            // words passing through this node
    };

public:
    /**
     * @param words  word list
     * @param prefix prefix to count
     * @return       number of words with the given prefix
     */
    int prefixCount(std::vector<std::string>& words, std::string prefix) {
        Node* root = new Node();

        for (auto& word : words) {
            Node* node = root;

            for (char c : word) {
                if (!node->children.count(c)) node->children[c] = new Node();
                node = node->children[c];
                node->prefixCount++;                    // this word passes through here
            }
        }

        Node* node = root;

        for (char c : prefix) {
            if (!node->children.count(c)) return 0;     // prefix absent
            node = node->children[c];
        }

        return node->prefixCount;
    }
};
