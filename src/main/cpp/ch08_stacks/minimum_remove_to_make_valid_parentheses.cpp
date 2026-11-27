#include <string>
#include <stack>
#include <unordered_set>

class MinimumRemoveToMakeValidParentheses {
public:
    /**
     * @param s input string
     * @return  minimal-removal valid string
     */
    std::string minRemoveToMakeValid(std::string s) {
        std::stack<int> stack;
        std::unordered_set<int> remove;

        for (int i = 0; i < (int)s.size(); i++) {
            if (s[i] == '(') stack.push(i);
            else if (s[i] == ')') {
                if (stack.empty()) remove.insert(i);
                else stack.pop();
            }
        }

        while (!stack.empty()) { remove.insert(stack.top()); stack.pop(); }

        std::string result;

        for (int i = 0; i < (int)s.size(); i++) {
            if (!remove.count(i)) result += s[i];
        }

        return result;
    }
};
