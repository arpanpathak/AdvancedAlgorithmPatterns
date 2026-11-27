#include <string>

class ValidAnagram {
public:
    /**
     * @param s first string
     * @param t second string
     * @return  true iff t is an anagram of s
     */
    bool isAnagram(std::string s, std::string t) {
        if (s.size() != t.size()) return false;

        int count[26] = {0};

        for (int i = 0; i < (int)s.size(); i++) {
            count[s[i] - 'a']++;             // s contributes +1
            count[t[i] - 'a']--;             // t contributes -1
        }

        for (int c : count) if (c != 0) return false;
        return true;
    }
};
