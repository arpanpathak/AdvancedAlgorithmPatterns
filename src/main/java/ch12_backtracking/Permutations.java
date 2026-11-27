import java.util.*;

public class Permutations {
    /**
     * @param nums array of distinct integers
     * @return     every permutation of nums
     */
    public List<List<Integer>> permute(int[] nums) {
        List<List<Integer>> result = new ArrayList<>();
        backtrack(0, nums, result);
        return result;
    }

    private void backtrack(int start, int[] nums, List<List<Integer>> result) {
        if (start == nums.length - 1) {                    // one element left: complete
            List<Integer> perm = new ArrayList<>();

            for (int x : nums) perm.add(x);
            result.add(perm);
            return;
        }

        for (int i = start; i < nums.length; i++) {
            swap(nums, start, i);                          // choose for position start
            backtrack(start + 1, nums, result);            // fix the rest
            swap(nums, start, i);                          // swap back: undo
        }
    }

    private void swap(int[] nums, int i, int j) {
        int tmp = nums[i]; nums[i] = nums[j]; nums[j] = tmp;
    }
}
