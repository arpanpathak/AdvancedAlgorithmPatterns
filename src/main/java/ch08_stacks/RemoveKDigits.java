import java.util.*;

public class RemoveKDigits {
    /**
     * @param num digit string (no leading zeros)
     * @param k   how many digits to remove
     * @return    smallest number obtainable after removing k digits
     */
    public String removeKdigits(String num, int k) {
        if (k >= num.length()) return "0";

        Deque<Character> stack = new ArrayDeque<>();
        int remaining = k;

        for (char c : num.toCharArray()) {
            while (remaining > 0 && !stack.isEmpty() && stack.peek() > c) {
                remaining--;                   // pop larger kept digits
                stack.pop();
            }
            stack.push(c);
        }

        StringBuilder sb = new StringBuilder();

        while (!stack.isEmpty()) sb.append(stack.pollLast());   // stack is reversed
        String s = sb.toString();

        if (remaining > 0) s = s.substring(0, s.length() - remaining);  // trim increasing tail
        s = s.replaceFirst("^0+", "");         // strip leading zeros
        return s.isEmpty() ? "0" : s;
    }
}
