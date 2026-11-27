#include <string>
#include <vector>

class FirstUniqueCharacter {
public:
    /**
     * @param s input string
     * @return  index of the first character that appears exactly once, -1 if none
     */
    int firstUniqChar(std::string s) {
        int count[26] = {0};                           // lowercase alphabet

        for (char c : s) count[c - 'a']++;

        for (int i = 0; i < (int)s.size(); i++) {
            if (count[s[i] - 'a'] == 1) return i;      // first index with count 1
        }

        return -1;
    }
};
