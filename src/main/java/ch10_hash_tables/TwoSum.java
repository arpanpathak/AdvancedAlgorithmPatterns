import java.util.*;

public class TwoSum {
    /**
     * @param nums   array of integers (exactly one solution exists)
     * @param target desired sum
     * @return       indices of the two elements summing to target
     */
    public int[] twoSum(int[] nums, int target) {
        Map<Integer, Integer> seen = new HashMap<>();   // value -> index

        for (int i = 0; i < nums.length; i++) {
            int complement = target - nums[i];
            if (seen.containsKey(complement)) {
                return new int[]{seen.get(complement), i};
            }
            seen.put(nums[i], i);
        }

        return new int[0];
    }
}
