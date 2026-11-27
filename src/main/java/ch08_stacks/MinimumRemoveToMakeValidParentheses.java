import java.util.*;

public class MinimumRemoveToMakeValidParentheses {
    /**
     * @param s input string
     * @return  minimal-removal valid string
     */
    public String minRemoveToMakeValid(String s) {
        Deque<Integer> stack = new ArrayDeque<>();
        Set<Integer> remove = new HashSet<>();

        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '(') stack.push(i);
            else if (c == ')') {
                if (stack.isEmpty()) remove.add(i);
                else stack.pop();
            }
        }
        remove.addAll(stack);     // unmatched opens

        StringBuilder sb = new StringBuilder();

        for (int i = 0; i < s.length(); i++) {
            if (!remove.contains(i)) sb.append(s.charAt(i));
        }

        return sb.toString();
    }
}
