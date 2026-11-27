import java.util.*;

public class SlidingWindowMaximum {
    /**
     * @param nums input array
     * @param k    window size
     * @return     max of each length-k window
     */
    public int[] maxSlidingWindow(int[] nums, int k) {
        Deque<Integer> deque = new ArrayDeque<>();   // indices, decreasing values
        int[] result = new int[nums.length - k + 1];
        int idx = 0;

        for (int i = 0; i < nums.length; i++) {
            while (!deque.isEmpty() && deque.peekFirst() <= i - k) deque.pollFirst();  // expiry
            while (!deque.isEmpty() && nums[deque.peekLast()] <= nums[i]) deque.pollLast();  // dominance
            deque.offerLast(i);

            if (i >= k - 1) result[idx++] = nums[deque.peekFirst()];   // window's max
        }

        return result;
    }
}
