import java.util.*;

public class RemoveDuplicateLetters {
    /**
     * @param s input string
     * @return  smallest lexicographic result with each letter once
     */
    public String removeDuplicateLetters(String s) {
        int[] last = new int[26];
        boolean[] placed = new boolean[26];
        Deque<Character> stack = new ArrayDeque<>();

        for (int i = 0; i < s.length(); i++) last[s.charAt(i) - 'a'] = i;

        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (placed[c - 'a']) continue;

            while (!stack.isEmpty() && stack.peek() > c && last[stack.peek() - 'a'] > i) {
                placed[stack.pop() - 'a'] = false;
            }

            stack.push(c);
            placed[c - 'a'] = true;
        }

        StringBuilder sb = new StringBuilder();

        for (char c : stack) sb.append(c);
        return sb.reverse().toString();
    }
}
