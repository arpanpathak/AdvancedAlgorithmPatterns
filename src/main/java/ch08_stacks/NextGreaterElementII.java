import java.util.*;

public class NextGreaterElementII {
    /**
     * @param nums circular array
     * @return     next greater element for each index, -1 if none
     */
    public int[] nextGreaterElements(int[] nums) {
        int n = nums.length;
        int[] result = new int[n];
        Arrays.fill(result, -1);
        Deque<Integer> stack = new ArrayDeque<>();

        for (int i = 0; i < 2 * n; i++) {
            int cur = nums[i % n];

            while (!stack.isEmpty() && nums[stack.peek()] < cur) {
                result[stack.pop()] = cur;
            }
            if (i < n) stack.push(i);                // push only first-pass indices
        }

        return result;
    }
}
