#include <string>
#include <unordered_set>
#include <vector>

class WordBreakII {
    void backtrack(const std::string& s, int i, std::string cur,
                   const std::unordered_set<std::string>& set,
                   std::vector<std::string>& result) {
        if (i == (int)s.size()) {
            result.push_back(cur.substr(0, cur.size() - 1));   // drop the trailing space
            return;
        }

        for (int j = i; j < (int)s.size(); j++) {
            std::string prefix = s.substr(i, j - i + 1);
            if (set.count(prefix)) {
                backtrack(s, j + 1, cur + prefix + " ", set, result);
            }
        }
    }

public:
    /**
     * @param s        the string to segment
     * @param wordDict dictionary words
     * @return         all sentences formed by valid segmentations
     */
    std::vector<std::string> wordBreak(std::string s, std::vector<std::string>& wordDict) {
        std::unordered_set<std::string> set(wordDict.begin(), wordDict.end());
        std::vector<std::string> result;
        backtrack(s, 0, "", set, result);
        return result;
    }
};
