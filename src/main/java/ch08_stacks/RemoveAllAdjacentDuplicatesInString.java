import java.util.*;

public class RemoveAllAdjacentDuplicatesInString {
    /**
     * @param s input string
     * @return  string after removing adjacent equal pairs
     */
    public String removeDuplicates(String s) {
        Deque<Character> stack = new ArrayDeque<>();

        for (char c : s.toCharArray()) {
            if (!stack.isEmpty() && stack.peek() == c) stack.pop();
            else stack.push(c);
        }

        StringBuilder sb = new StringBuilder();

        for (char c : stack) sb.append(c);
        return sb.reverse().toString();
    }
}
