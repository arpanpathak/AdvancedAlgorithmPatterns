import java.util.*;

public class EvaluateReversePolishNotation {
    private static final Set<String> SYMBOLS = Set.of("+", "-", "*", "/");

    /**
     * @param tokens RPN tokens (integers and operators)
     * @return       the evaluated result
     */
    public int evalRPN(String[] tokens) {
        Deque<Integer> stack = new ArrayDeque<>();

        for (String t : tokens) {
            if (SYMBOLS.contains(t)) {
                int op2 = stack.pop();                 // second operand was pushed later
                int op1 = stack.pop();
                stack.push(switch (t) {
                    case "+" -> op1 + op2;
                    case "-" -> op1 - op2;
                    case "*" -> op1 * op2;
                    default -> op1 / op2;              // Java: truncates toward zero
                });
            } else {
                stack.push(Integer.parseInt(t));
            }
        }

        return stack.pop();
    }
}
