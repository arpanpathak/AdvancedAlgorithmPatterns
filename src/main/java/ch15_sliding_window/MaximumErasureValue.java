import java.util.*;

public class MaximumErasureValue {
    /**
     * @param nums input array
     * @return     max sum of a subarray with all distinct elements
     */
    public int maximumUniqueSubarray(int[] nums) {
        Set<Integer> set = new HashSet<>();
        int sum = 0, start = 0, best = 0;

        for (int num : nums) {
            while (set.contains(num)) {            // shrink past the duplicate
                sum -= nums[start];
                set.remove(nums[start++]);
            }
            sum += num;
            best = Math.max(best, sum);
            set.add(num);
        }

        return best;
    }
}
