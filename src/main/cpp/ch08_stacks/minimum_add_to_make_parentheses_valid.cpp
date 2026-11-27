class MinimumAddToMakeParenthesesValid {
public:
    /**
     * @param s parentheses string
     * @return  min insertions to make it valid
     */
    int minAddToMakeValid(std::string s) {
        int open = 0, stray = 0;

        for (char c : s) {
            if (c == '(') open++;
            else if (open > 0) open--;
            else stray++;
        }

        return open + stray;
    }
};
