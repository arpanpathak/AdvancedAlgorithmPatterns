#include <stack>
#include <string>

class LongestValidParentheses {
public:
    /**
     * @param s parentheses string
     * @return  length of the longest valid substring
     */
    int longestValidParentheses(std::string s) {
        std::stack<int> st;
        st.push(-1);                               // base before the first chain
        int max = 0;

        for (int i = 0; i < (int)s.size(); i++) {
            if (s[i] == '(') {
                st.push(i);                        // push the index of '('
            } else {
                st.pop();                          // match the last '(' (or drop the base)

                if (st.empty()) {
                    st.push(i);                    // unmatched ')': new base
                } else {
                    max = std::max(max, i - st.top());
                }
            }
        }

        return max;
    }
};
