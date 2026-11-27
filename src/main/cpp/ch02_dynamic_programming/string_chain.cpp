#include <vector>
#include <string>
#include <unordered_map>
#include <algorithm>

class LongestStringChain {
public:
    /**
     * @param words input words
     * @return      longest chain length
     */
    int longestStrChain(std::vector<std::string>& words) {
        std::sort(words.begin(), words.end(),
                  [](auto& a, auto& b) { return a.size() < b.size(); });

        std::unordered_map<std::string, int> dp;
        int best = 1;

        for (auto& word : words) {
            int cur = 1;

            for (int i = 0; i < (int)word.size(); i++) {
                std::string prev = word.substr(0, i) + word.substr(i + 1);
                if (dp.count(prev)) cur = std::max(cur, dp[prev] + 1);
            }
            dp[word] = cur;
            best = std::max(best, cur);
        }

        return best;
    }
};
