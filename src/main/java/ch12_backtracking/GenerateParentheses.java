import java.util.*;

public class GenerateParentheses {
    /**
     * @param n number of parentheses pairs
     * @return  all well-formed strings of n pairs
     */
    public List<String> generateParenthesis(int n) {
        List<String> result = new ArrayList<>();
        backtrack(n, n, new StringBuilder(), result);
        return result;
    }

    private void backtrack(int open, int close, StringBuilder sb, List<String> result) {
        if (open == 0 && close == 0) {                     // all placed: complete
            result.add(sb.toString());
            return;
        }

        if (open > 0) {                                    // a '(' is always legal
            sb.append('(');
            backtrack(open - 1, close, sb, result);
            sb.setLength(sb.length() - 1);                 // undo
        }

        if (close > open) {                                // ')' only while a '(' is open
            sb.append(')');
            backtrack(open, close - 1, sb, result);
            sb.setLength(sb.length() - 1);                 // undo
        }
    }
}
