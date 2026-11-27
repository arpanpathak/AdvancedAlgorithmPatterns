#include <string>
#include <vector>
#include <unordered_set>

class UniqueLength3PalindromicSubsequences {
public:
    /**
     * @param s input string
     * @return  count of distinct length-3 palindromes
     */
    int countPalindromicSubsequence(std::string s) {
        std::vector<int> first(26, -1), last(26, -1);

        for (int i = 0; i < (int)s.size(); i++) {
            int idx = s[i] - 'a';
            if (first[idx] == -1) first[idx] = i;
            last[idx] = i;
        }

        int count = 0;

        for (int c = 0; c < 26; c++) {
            if (first[c] == -1) continue;

            std::unordered_set<char> middles;

            for (int i = first[c] + 1; i < last[c]; i++) middles.insert(s[i]);
            count += middles.size();
        }

        return count;
    }
};
