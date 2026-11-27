import java.util.*;

public class SubarraySumEqualsK {
    /**
     * @param nums input array (may contain negatives)
     * @param k    target subarray sum
     * @return     number of contiguous subarrays with sum == k
     */
    public int subarraySum(int[] nums, int k) {
        Map<Integer, Integer> freq = new HashMap<>();
        freq.put(0, 1);                       // the empty prefix

        int count = 0, sum = 0;

        for (int num : nums) {
            sum += num;
            count += freq.getOrDefault(sum - k, 0);   // earlier prefixes completing a k-sum window
            freq.merge(sum, 1, Integer::sum);
        }

        return count;
    }
}
