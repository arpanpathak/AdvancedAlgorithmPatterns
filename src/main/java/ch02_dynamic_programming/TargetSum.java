import java.util.*;

public class TargetSum {
    /**
     * @param nums   input values
     * @param target target expression sum
     * @return       number of +/- assignments reaching target
     */
    public int findTargetSumWays(int[] nums, int target) {
        Map<String, Integer> memo = new HashMap<>();
        return ways(nums, target, 0, 0, memo);
    }

    private int ways(int[] nums, int target, int i, int sum, Map<String, Integer> memo) {
        String key = i + " " + sum;
        if (memo.containsKey(key)) return memo.get(key);
        if (i == nums.length) return sum == target ? 1 : 0;

        int count = ways(nums, target, i + 1, sum + nums[i], memo)
                  + ways(nums, target, i + 1, sum - nums[i], memo);
        memo.put(key, count);
        return count;
    }
}
