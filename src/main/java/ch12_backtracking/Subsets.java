import java.util.*;

public class Subsets {
    /**
     * @param nums array of distinct integers
     * @return     every subset of nums (the power set)
     */
    public List<List<Integer>> subsets(int[] nums) {
        List<List<Integer>> result = new ArrayList<>();
        backtrack(0, nums, new ArrayList<>(), result);
        return result;
    }

    private void backtrack(int start, int[] nums, List<Integer> current, List<List<Integer>> result) {
        result.add(new ArrayList<>(current));        // record this node: it IS a subset

        for (int i = start; i < nums.length; i++) {
            current.add(nums[i]);                    // include nums[i]
            backtrack(i + 1, nums, current, result);
            current.remove(current.size() - 1);      // undo
        }
    }
}
