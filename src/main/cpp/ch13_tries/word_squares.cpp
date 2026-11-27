#include <string>
#include <unordered_map>
#include <vector>

class WordSquares {
    struct Node {
        std::unordered_map<char, Node*> children;
        std::vector<int> wordIndices;                    // words passing through this node
    };

    std::vector<std::string> words;

    void backtrack(std::vector<std::string>& square, Node* root,
                   std::vector<std::vector<std::string>>& result) {
        int size = square.size();
        if (size == (int)words[0].size()) {              // all rows chosen: a valid square
            result.push_back(square);
            return;
        }

        std::string prefix;                              // the column of chosen rows

        for (int i = 0; i < size; i++) prefix += square[i][size];

        Node* node = root;

        for (char c : prefix) {
            if (!node->children.count(c)) return;        // no word fits: prune
            node = node->children[c];
        }

        for (int idx : node->wordIndices) {
            square.push_back(words[idx]);
            backtrack(square, root, result);
            square.pop_back();                           // undo
        }
    }

public:
    /**
     * @param words unique words of equal length
     * @return      all word squares
     */
    std::vector<std::vector<std::string>> wordSquares(std::vector<std::string>& words) {
        this->words = words;
        Node* root = new Node();

        for (int i = 0; i < (int)words.size(); i++) {    // build the index trie
            Node* node = root;

            for (char c : words[i]) {
                if (!node->children.count(c)) node->children[c] = new Node();
                node = node->children[c];
                node->wordIndices.push_back(i);          // every prefix-node remembers this word
            }
        }

        std::vector<std::vector<std::string>> result;

        for (auto& word : words) {
            std::vector<std::string> square{word};
            backtrack(square, root, result);
        }

        return result;
    }
};
