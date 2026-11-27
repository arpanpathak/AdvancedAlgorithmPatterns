public class BasicCalculatorIII {
    private int index = 0;

    /**
     * @param s expression with + - * / ( ) and spaces
     * @return  the evaluated value
     */
    public int calculate(String s) {
        index = 0;
        return evaluate(s);
    }

    private int evaluate(String s) {
        Deque<Integer> stack = new ArrayDeque<>();
        int num = 0;
        char op = '+';

        while (index < s.length()) {
            char c = s.charAt(index++);

            if (Character.isDigit(c)) {
                num = num * 10 + (c - '0');
            } else if (c == '(') {
                num = evaluate(s);                 // sub-expression -> a term
            } else if (c == ')') {
                break;                             // done with this level
            } else if (c != ' ') {
                switch (op) {
                    case '+': stack.push(num); break;
                    case '-': stack.push(-num); break;
                    case '*': stack.push(stack.pop() * num); break;
                    case '/': stack.push(stack.pop() / num); break;
                }
                op = c;
                num = 0;
            }
        }

        int result = 0;
        switch (op) {
            case '+': while (!stack.isEmpty()) result += stack.pop(); result += num; break;
            case '-': while (!stack.isEmpty()) result += stack.pop(); result -= num; break;
            case '*': result = 1; while (!stack.isEmpty()) result *= stack.pop(); result *= num; break;
            default:  while (!stack.isEmpty()) result += stack.pop(); result /= num;
        }

        return result;
    }
}
