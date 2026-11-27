#include <string>
#include <vector>
#include <unordered_set>

class WordBreakII {
public:
    /**
     * @param s        input string
     * @param wordDict dictionary
     * @return         all valid segmentations
     */
    std::vector<std::string> wordBreak(std::string s, std::vector<std::string>& wordDict) {
        std::unordered_set<std::string> set(wordDict.begin(), wordDict.end());
        std::unordered_map<int, std::vector<std::string>> memo;

        std::function<std::vector<std::string>(int)> solve = [&](int start) {
            if (memo.count(start)) return memo[start];
            if (start == (int)s.size()) return std::vector<std::string>{""};

            std::vector<std::string> result;

            for (int end = start + 1; end <= (int)s.size(); end++) {
                std::string word = s.substr(start, end - start);
                if (set.count(word)) {
                    for (auto& suffix : solve(end)) {
                        result.push_back(word + (suffix.empty() ? "" : " " + suffix));
                    }
                }
            }

            return memo[start] = result;
        };

        return solve(0);
    }
};
