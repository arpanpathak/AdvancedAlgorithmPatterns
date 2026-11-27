#include <map>
#include <string>
#include <vector>

class AutocompleteSystem {
    struct Node {
        std::map<char, Node*> children;                    // sorted: lexicographic tie-break
        int hotness = 0;
        bool isSentence = false;
    };

    Node* root = new Node();
    std::string prefix;

    void append(const std::string& word, int hotness) {
        Node* node = root;

        for (char c : word) {
            if (!node->children.count(c)) node->children[c] = new Node();
            node = node->children[c];
        }
        node->isSentence = true;
        node->hotness += hotness;                          // accumulate usage
    }

    void collect(Node* node, const std::string& sentence,
                 std::vector<std::pair<std::string, int>>& out) {
        if (node->isSentence) out.push_back({sentence, node->hotness});
        for (auto& [ch, child] : node->children) {
            collect(child, sentence + ch, out);
        }
    }

public:
    /** @param sentences history sentences @param times usage counts */
    AutocompleteSystem(std::vector<std::string>& sentences, std::vector<int>& times) {
        for (int i = 0; i < (int)sentences.size(); i++) append(sentences[i], times[i]);
    }

    /**
     * @param c next typed character ('#' commits and resets)
     * @return  top-3 suggestions for the prefix built so far
     */
    std::vector<std::string> input(char c) {
        if (c == '#') {                                    // commit the sentence and reset
            append(prefix, 1);
            prefix.clear();
            return {};
        }

        prefix += c;
        Node* node = root;

        for (char ch : prefix) {
            if (!node->children.count(ch)) return {};      // no sentences with this prefix
            node = node->children[ch];
        }

        std::vector<std::pair<std::string, int>> candidates;
        collect(node, prefix, candidates);

        std::sort(candidates.begin(), candidates.end(),
                  [](const auto& a, const auto& b) {
                      if (a.second != b.second) return a.second > b.second;  // hotness desc
                      return a.first < b.first;            // lexicographic tie-break
                  });

        std::vector<std::string> result;

        for (int i = 0; i < 3 && i < (int)candidates.size(); i++) result.push_back(candidates[i].first);
        return result;
    }
};
