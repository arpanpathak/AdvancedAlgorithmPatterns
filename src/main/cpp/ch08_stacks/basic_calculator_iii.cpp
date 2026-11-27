#include <string>
#include <stack>

class BasicCalculatorIII {
    int index = 0;

    int evaluate(const std::string& s) {
        std::stack<int> stack;
        int num = 0;
        char op = '+';

        while (index < (int)s.size()) {
            char c = s[index++];

            if (std::isdigit(c)) {
                num = num * 10 + (c - '0');
            } else if (c == '(') {
                num = evaluate(s);                 // sub-expression -> a term
            } else if (c == ')') {
                break;                             // done with this level
            } else if (c != ' ') {
                switch (op) {
                    case '+': stack.push(num); break;
                    case '-': stack.push(-num); break;
                    case '*': { int t = stack.top(); stack.pop(); stack.push(t * num); break; }
                    case '/': { int t = stack.top(); stack.pop(); stack.push(t / num); break; }
                }
                op = c;
                num = 0;
            }
        }

        int result = 0;
        if (op == '*') result = 1;
        while (!stack.empty()) { result += stack.top(); stack.pop(); }

        switch (op) {
            case '+': return result + num;
            case '-': return result - num;
            case '*': return result * num;
            default:  return result / num;
        }
    }

public:
    /**
     * @param s expression with + - * / ( ) and spaces
     * @return  the evaluated value
     */
    int calculate(std::string s) {
        index = 0;
        return evaluate(s);
    }
};
