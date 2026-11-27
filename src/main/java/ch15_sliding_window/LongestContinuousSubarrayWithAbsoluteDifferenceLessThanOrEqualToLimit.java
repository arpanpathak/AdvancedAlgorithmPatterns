import java.util.ArrayDeque;
import java.util.Deque;

public class LongestContinuousSubarrayWithAbsoluteDifferenceLessThanOrEqualToLimit {
    public int longestSubarray(int[] nums, int limit) {
        Deque<Integer> maxQueue = new ArrayDeque<>();
        Deque<Integer> minQueue = new ArrayDeque<>();

        int left = 0;
        int result = 0;

        for (int right = 0; right < nums.length; right++) {
            while (!maxQueue.isEmpty() && nums[right] > maxQueue.peekLast()) {
                maxQueue.pollLast();
            }
            maxQueue.offerLast(nums[right]);

            while (!minQueue.isEmpty() && nums[right] < minQueue.peekLast()) {
                minQueue.pollLast();
            }
            minQueue.offerLast(nums[right]);

            while (maxQueue.peekFirst() - minQueue.peekFirst() > limit) {
                if (maxQueue.peekFirst() == nums[left]) maxQueue.pollFirst();
                if (minQueue.peekFirst() == nums[left]) minQueue.pollFirst();
                left++;
            }

            result = Math.max(result, right - left + 1);
        }

        return result;
    }
}
