#include <stack>
#include <string>

class ValidParentheses {
public:
    /**
     * @param s input string of bracket characters
     * @return  true iff every opener is matched in correct nesting order
     */
    bool isValid(std::string s) {
        std::stack<char> st;

        for (char c : s) {
            if (c == '(' || c == '[' || c == '{') {
                st.push(c);                                          // opener: remember it
            } else {
                if (st.empty()) return false;                        // closer with no opener
                char top = st.top(); st.pop();
                if ((c == ')' && top != '(') ||
                    (c == ']' && top != '[') ||
                    (c == '}' && top != '{')) return false;          // mismatch
            }
        }

        return st.empty();                                           // any leftover opener?
    }
};
