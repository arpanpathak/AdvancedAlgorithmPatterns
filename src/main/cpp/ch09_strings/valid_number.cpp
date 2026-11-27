#include <string>
#include <cctype>

class ValidNumber {
public:
    /**
     * @param s input string
     * @return  true iff a valid number
     */
    bool isNumber(std::string s) {
        bool hasNum = false, hasDot = false, hasE = false, digitsAfterE = false;

        size_t start = s.find_first_not_of(' ');
        size_t end = s.find_last_not_of(' ');
        if (start == std::string::npos) return false;
        s = s.substr(start, end - start + 1);

        for (size_t i = 0; i < s.size(); i++) {
            char c = s[i];

            if (std::isdigit(c)) { hasNum = true; digitsAfterE = true; }
            else if (c == '.') {
                if (hasDot || hasE) return false;
                hasDot = true;
            }
            else if (c == 'e' || c == 'E') {
                if (hasE || !hasNum) return false;
                hasE = true;
                digitsAfterE = false;
            }
            else if (c == '+' || c == '-') {
                if (i > 0 && s[i - 1] != 'e' && s[i - 1] != 'E') return false;
            }
            else return false;
        }

        return hasNum && digitsAfterE;
    }
};
