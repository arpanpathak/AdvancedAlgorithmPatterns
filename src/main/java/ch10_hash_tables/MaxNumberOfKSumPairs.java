import java.util.*;

public class MaxNumberOfKSumPairs {
    /**
     * @param nums input array
     * @param k    target sum
     * @return     max number of pairs
     */
    public int maxOperations(int[] nums, int k) {
        Map<Integer, Integer> map = new HashMap<>();
        int count = 0;

        for (int num : nums) {
            int complement = k - num;
            if (map.getOrDefault(complement, 0) > 0) {
                count++;
                map.put(complement, map.get(complement) - 1);    // consume
            } else {
                map.put(num, map.getOrDefault(num, 0) + 1);      // stash
            }
        }

        return count;
    }
}
