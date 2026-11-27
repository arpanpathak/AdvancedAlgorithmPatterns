#include <string>

class BasicCalculatorII {
public:
    /**
     * @param s expression with + - * / (no parentheses)
     * @return  the evaluated value
     */
    int calculate(std::string s) {
        int current = 0, result = 0, last = 0;
        char op = '+';

        for (int i = 0; i < (int)s.size(); i++) {
            char c = s[i];
            if (std::isdigit(c)) current = current * 10 + (c - '0');
            if ((!std::isdigit(c) && c != ' ') || i == (int)s.size() - 1) {
                switch (op) {
                    case '+': result += last; last = current; break;
                    case '-': result += last; last = -current; break;
                    case '*': last *= current; break;
                    case '/': last /= current; break;
                }
                op = c;
                current = 0;
            }
        }

        return result + last;
    }
};
