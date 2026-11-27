import java.util.*;

public class SubsetsII {
    /**
     * @param nums array with possible duplicates
     * @return     all distinct subsets
     */
    public List<List<Integer>> subsetsWithDup(int[] nums) {
        Arrays.sort(nums);
        List<List<Integer>> result = new ArrayList<>();

        backtrack(result, new ArrayList<>(), nums, 0);
        return result;
    }

    private void backtrack(List<List<Integer>> result, List<Integer> cur,
                           int[] nums, int start) {
        result.add(new ArrayList<>(cur));

        for (int i = start; i < nums.length; i++) {
            if (i > start && nums[i] == nums[i - 1]) continue;

            cur.add(nums[i]);
            backtrack(result, cur, nums, i + 1);
            cur.remove(cur.size() - 1);
        }
    }
}
