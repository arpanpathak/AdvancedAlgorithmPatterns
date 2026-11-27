import java.util.*;

public class DailyTemperatures {
    /**
     * @param temperatures daily temperatures
     * @return            days until a warmer day, 0 if none
     */
    public int[] dailyTemperatures(int[] temperatures) {
        int[] result = new int[temperatures.length];
        Deque<Integer> stack = new ArrayDeque<>();   // indices of unresolved days

        for (int i = 0; i < temperatures.length; i++) {
            while (!stack.isEmpty() && temperatures[i] > temperatures[stack.peek()]) {
                int idx = stack.pop();
                result[idx] = i - idx;               // first warmer day is i
            }
            stack.push(i);
        }

        return result;                               // leftovers already 0
    }
}
