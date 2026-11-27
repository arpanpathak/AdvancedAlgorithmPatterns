import java.util.*;

public class ContinuousSubarraySum {
    /**
     * @param nums input array
     * @param k    modulus
     * @return     true iff a length >= 2 multiple-of-k subarray exists
     */
    public boolean checkSubarraySum(int[] nums, int k) {
        Map<Integer, Integer> first = new HashMap<>();
        first.put(0, -1);
        int sum = 0;

        for (int i = 0; i < nums.length; i++) {
            sum = (sum + nums[i]) % k;

            if (first.containsKey(sum)) {
                if (i - first.get(sum) >= 2) return true;
            } else {
                first.put(sum, i);
            }
        }

        return false;
    }
}
