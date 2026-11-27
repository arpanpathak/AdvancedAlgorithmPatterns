#include <vector>
#include <string>
#include <unordered_map>

class WordSearchII {
    struct TrieNode {
        std::unordered_map<char, TrieNode*> children;
        std::string word;
    };

    int m, n;
    int dirs[4][2] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    void dfs(std::vector<std::vector<char>>& board, int r, int c,
             TrieNode* node, std::vector<std::string>& result) {
        if (r < 0 || c < 0 || r >= m || c >= n) return;

        char ch = board[r][c];
        if (ch == '#') return;

        if (!node->children.count(ch)) return;
        TrieNode* next = node->children[ch];

        if (!next->word.empty()) {
            result.push_back(next->word);
            next->word.clear();
        }

        board[r][c] = '#';

        for (auto& d : dirs) dfs(board, r + d[0], c + d[1], next, result);
        board[r][c] = ch;
    }

public:
    /**
     * @param board letter grid
     * @param words dictionary
     * @return      all words found on the board
     */
    std::vector<std::string> findWords(std::vector<std::vector<char>>& board, std::vector<std::string>& words) {
        TrieNode* root = new TrieNode();

        for (auto& w : words) {
            TrieNode* node = root;

            for (char c : w) {
                if (!node->children.count(c)) node->children[c] = new TrieNode();
                node = node->children[c];
            }
            node->word = w;
        }

        m = board.size();
        n = board[0].size();
        std::vector<std::string> result;

        for (int r = 0; r < m; r++)
            for (int c = 0; c < n; c++)
                dfs(board, r, c, root, result);
        return result;
    }
};
