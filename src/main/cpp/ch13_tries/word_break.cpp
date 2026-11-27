#include <string>
#include <unordered_map>
#include <vector>

class WordBreak {
    struct Node {
        std::unordered_map<char, Node*> children;
        bool endOfWord = false;
    };

    bool canSegment(int i, const std::string& s, Node* root,
                    std::vector<int>& dp) {
        if (dp[i] != -1) return dp[i];                     // memoized

        Node* node = root;

        for (int j = i; j < (int)s.size(); j++) {
            if (!node->children.count(s[j])) break;        // no word can start here
            node = node->children[s[j]];
            if (node->endOfWord && canSegment(j + 1, s, root, dp)) {
                dp[i] = 1;
                return true;
            }
        }
        dp[i] = 0;
        return false;
    }

public:
    /**
     * @param s       string to segment
     * @param wordDict dictionary of allowed words
     * @return        true iff s can be split into dictionary words
     */
    bool wordBreak(std::string s, std::vector<std::string>& wordDict) {
        Node* root = new Node();

        for (auto& w : wordDict) {                         // build the trie
            Node* node = root;

            for (char c : w) {
                if (!node->children.count(c)) node->children[c] = new Node();
                node = node->children[c];
            }
            node->endOfWord = true;
        }

        std::vector<int> dp(s.size() + 1, -1);
        dp[s.size()] = 1;                                  // empty suffix: yes
        return canSegment(0, s, root, dp);
    }
};
