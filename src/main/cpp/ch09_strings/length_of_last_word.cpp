#include <string>

class LengthOfLastWord {
public:
    /**
     * @param s input string
     * @return  length of the last word
     */
    int lengthOfLastWord(std::string s) {
        int i = s.size() - 1, len = 0;

        while (i >= 0 && s[i] == ' ') i--;
        while (i >= 0 && s[i] != ' ') { len++; i--; }
        return len;
    }
};
