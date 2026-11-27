#include <string>

class CheckIfAParenthesesStringCanBeValid {
public:
    /**
     * @param s      parentheses string
     * @param locked '1' fixed, '0' flexible
     * @return       true iff the string can be valid
     */
    bool canBeValid(std::string s, std::string locked) {
        if (s.size() % 2 != 0) return false;

        int open = 0;

        for (int i = 0; i < (int)s.size(); i++) {
            if (s[i] == '(' || (s[i] == ')' && locked[i] == '0')) open++;
            else open--;

            if (open < 0) return false;
        }

        int close = 0;

        for (int i = s.size() - 1; i >= 0; i--) {
            if (s[i] == ')' || (s[i] == '(' && locked[i] == '0')) close++;
            else close--;

            if (close < 0) return false;
        }

        return true;
    }
};
