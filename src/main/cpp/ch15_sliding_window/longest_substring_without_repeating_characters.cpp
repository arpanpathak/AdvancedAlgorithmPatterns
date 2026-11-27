#include <string>
#include <vector>

class LongestSubstringWithoutRepeatingCharacters {
public:
    /**
     * @param s input string
     * @return  length of the longest substring with no repeated characters
     */
    int lengthOfLongestSubstring(std::string s) {
        std::vector<int> lastIndex(256, -1);
        int max = 0, start = 0;

        for (int i = 0; i < (int)s.size(); i++) {
            start = std::max(start, lastIndex[(unsigned char)s[i]] + 1);   // jump past the repeat
            max = std::max(max, i - start + 1);
            lastIndex[(unsigned char)s[i]] = i;    // remember for the future
        }

        return max;
    }
};
