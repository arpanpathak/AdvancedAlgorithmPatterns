#include <cctype>
#include <stack>
#include <string>
#include <vector>

class EvaluateReversePolishNotation {
public:
    /**
     * @param tokens RPN tokens (integers and operators)
     * @return       the evaluated result
     */
    int evalRPN(std::vector<std::string>& tokens) {
        std::stack<int> st;

        for (auto& t : tokens) {
            if (t.size() == 1 && !std::isdigit(t[0])) {     // an operator
                int op2 = st.top(); st.pop();               // second operand pushed later
                int op1 = st.top(); st.pop();
                if (t == "+") st.push(op1 + op2);
                else if (t == "-") st.push(op1 - op2);
                else if (t == "*") st.push(op1 * op2);
                else st.push(op1 / op2);                    // C++: truncates toward zero
            } else {
                st.push(std::stoi(t));
            }
        }

        return st.top();
    }
};
