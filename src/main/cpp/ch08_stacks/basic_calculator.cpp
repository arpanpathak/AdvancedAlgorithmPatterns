#include <string>
#include <stack>

class BasicCalculator {
public:
    /**
     * @param s expression with + - ( ) and spaces
     * @return  the evaluated value
     */
    int calculate(std::string s) {
        int result = 0, number = 0, sign = 1;
        std::stack<int> signs;
        signs.push(1);

        for (char c : s) {
            if (std::isdigit(c)) {
                number = number * 10 + (c - '0');
            } else if (c == '+') {
                result += sign * number;
                number = 0;
                sign = signs.top();
            } else if (c == '-') {
                result += sign * number;
                number = 0;
                sign = -signs.top();
            } else if (c == '(') {
                signs.push(sign);
            } else if (c == ')') {
                signs.pop();
            }
        }

        return result + sign * number;
    }
};
