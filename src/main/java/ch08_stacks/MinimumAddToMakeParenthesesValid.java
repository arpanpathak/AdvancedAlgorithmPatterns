public class MinimumAddToMakeParenthesesValid {
    /**
     * @param s parentheses string
     * @return  min insertions to make it valid
     */
    public int minAddToMakeValid(String s) {
        int open = 0, stray = 0;

        for (char c : s.toCharArray()) {
            if (c == '(') open++;
            else if (open > 0) open--;
            else stray++;
        }

        return open + stray;
    }
}
