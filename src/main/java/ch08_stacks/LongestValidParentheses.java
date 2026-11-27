import java.util.*;

public class LongestValidParentheses {
    /**
     * @param s parentheses string
     * @return  length of the longest valid substring
     */
    public int longestValidParentheses(String s) {
        Deque<Integer> stack = new ArrayDeque<>();
        stack.push(-1);                            // base before the first chain
        int max = 0;

        for (int i = 0; i < s.length(); i++) {
            if (s.charAt(i) == '(') {
                stack.push(i);                     // push the index of '('
            } else {
                stack.pop();                       // match the last '(' (or drop the base)

                if (stack.isEmpty()) {
                    stack.push(i);                 // unmatched ')': new base
                } else {
                    max = Math.max(max, i - stack.peek());
                }
            }
        }

        return max;
    }
}
