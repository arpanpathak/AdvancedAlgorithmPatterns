import java.util.*;

public class SubarraySumsDivisibleByK {
    /**
     * @param nums input array (may be negative)
     * @param k    divisor
     * @return     number of contiguous subarrays with sum divisible by k
     */
    public int subarraysDivByK(int[] nums, int k) {
        Map<Integer, Integer> freq = new HashMap<>();
        freq.put(0, 1);                              // the empty prefix (remainder 0)

        int sum = 0, count = 0;

        for (int num : nums) {
            sum += num;
            int rem = Math.floorMod(sum, k);         // normalize negative remainders
            count += freq.getOrDefault(rem, 0);
            freq.merge(rem, 1, Integer::sum);
        }

        return count;
    }
}
