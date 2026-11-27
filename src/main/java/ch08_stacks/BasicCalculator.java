import java.util.*;

public class BasicCalculator {
    /**
     * @param s expression with + - ( ) and spaces
     * @return  the evaluated value
     */
    public int calculate(String s) {
        int result = 0, number = 0, sign = 1;
        Deque<Integer> stack = new ArrayDeque<>();
        stack.push(1);

        for (char c : s.toCharArray()) {
            if (Character.isDigit(c)) {
                number = number * 10 + (c - '0');
            } else if (c == '+') {
                result += sign * number;
                number = 0;
                sign = stack.peek();
            } else if (c == '-') {
                result += sign * number;
                number = 0;
                sign = -stack.peek();
            } else if (c == '(') {
                stack.push(sign);
            } else if (c == ')') {
                stack.pop();
            }
        }

        return result + sign * number;
    }
}
