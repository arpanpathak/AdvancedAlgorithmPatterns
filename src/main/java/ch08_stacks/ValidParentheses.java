import java.util.*;

public class ValidParentheses {
    /**
     * @param s input string of bracket characters
     * @return  true iff every opener is matched in correct nesting order
     */
    public boolean isValid(String s) {
        Deque<Character> stack = new ArrayDeque<>();

        for (char c : s.toCharArray()) {
            if (c == '(' || c == '[' || c == '{') {
                stack.push(c);                                       // opener: remember it
            } else {
                if (stack.isEmpty()) return false;                   // closer with no opener
                char top = stack.pop();
                if ((c == ')' && top != '(') ||
                    (c == ']' && top != '[') ||
                    (c == '}' && top != '{')) return false;          // mismatch
            }
        }

        return stack.isEmpty();                                      // any leftover opener?
    }
}
