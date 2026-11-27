import java.util.HashSet;
import java.util.Set;

public class MaximumSumOfDistinctSubarraysWithLengthK {
    public long maximumSubarraySum(int[] nums, int k) {
        if (nums.length < k) {
            return 0L;
        }

        Set<Integer> window = new HashSet<>();
        long windowSum = 0L;
        long maxSum = 0L;
        int windowStart = 0;

        for (int i = 0; i < nums.length; i++) {
            while (window.contains(nums[i]) || window.size() == k) {
                window.remove(nums[windowStart]);
                windowSum -= nums[windowStart++];
            }

            windowSum += nums[i];
            window.add(nums[i]);

            if (window.size() == k) {
                maxSum = Math.max(maxSum, windowSum);
            }
        }

        return maxSum;
    }
}
