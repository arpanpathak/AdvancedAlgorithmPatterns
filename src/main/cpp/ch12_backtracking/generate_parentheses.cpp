#include <string>
#include <vector>

class GenerateParentheses {
    void backtrack(int open, int close, std::string& cur, std::vector<std::string>& result) {
        if (open == 0 && close == 0) {                     // all placed: complete
            result.push_back(cur);
            return;
        }

        if (open > 0) {                                    // a '(' is always legal
            cur.push_back('(');
            backtrack(open - 1, close, cur, result);
            cur.pop_back();                                // undo
        }

        if (close > open) {                                // ')' only while a '(' is open
            cur.push_back(')');
            backtrack(open, close - 1, cur, result);
            cur.pop_back();                                // undo
        }
    }

public:
    /**
     * @param n number of parentheses pairs
     * @return  all well-formed strings of n pairs
     */
    std::vector<std::string> generateParenthesis(int n) {
        std::vector<std::string> result;
        std::string cur;
        backtrack(n, n, cur, result);
        return result;
    }
};
