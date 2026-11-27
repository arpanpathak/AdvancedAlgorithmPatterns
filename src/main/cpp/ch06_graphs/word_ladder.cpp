#include <queue>
#include <string>
#include <unordered_set>
#include <vector>

class WordLadder {
public:
    /**
     * @param beginWord starting word of the chain
     * @param endWord   target word
     * @param wordList  dictionary of allowed intermediate words
     * @return          shortest chain length (words in the sequence), 0 if impossible
     */
    int ladderLength(std::string beginWord, std::string endWord, std::vector<std::string>& wordList) {
        std::unordered_set<std::string> wordSet(wordList.begin(), wordList.end());
        if (!wordSet.count(endWord)) return 0;

        std::queue<std::pair<std::string, int>> q;
        q.push({beginWord, 1});

        while (!q.empty()) {
            auto [word, level] = q.front();
            q.pop();

            for (int i = 0; i < (int)word.size(); i++) {
                char original = word[i];

                for (char c = 'a'; c <= 'z'; c++) {
                    word[i] = c;
                    if (word == endWord) return level + 1;
                    if (wordSet.erase(word)) {
                        q.push({word, level + 1});
                    }
                }
                word[i] = original;
            }
        }

        return 0;
    }
};
