import java.util.*;

public class MinimumOperationsToConvertAllElementsToZero {
    /**
     * @param nums input array
     * @return     min operations (each decrements a subarray by 1)
     */
    public int minimumOperations(int[] nums) {
        Deque<Integer> stack = new ArrayDeque<>();
        int result = 0;

        for (int a : nums) {
            while (!stack.isEmpty() && stack.peek() > a) {
                int top = stack.pop();
                int prev = stack.isEmpty() ? 0 : stack.peek();
                result += top - prev;
            }
            if (stack.isEmpty() || stack.peek() < a) stack.push(a);
        }

        while (!stack.isEmpty()) {
            int top = stack.pop();
            int prev = stack.isEmpty() ? 0 : stack.peek();
            result += top - prev;
        }

        return result;
    }
}
