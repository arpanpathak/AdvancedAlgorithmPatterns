import java.util.*;

public class PermutationsII {
    private final List<List<Integer>> result = new ArrayList<>();

    /**
     * @param nums array with possible duplicates
     * @return     all unique permutations
     */
    public List<List<Integer>> permuteUnique(int[] nums) {
        backtrack(nums, 0);
        return result;
    }

    private void backtrack(int[] nums, int index) {
        if (index == nums.length) {
            List<Integer> perm = new ArrayList<>();

            for (int v : nums) perm.add(v);
            result.add(perm);
            return;
        }

        Set<Integer> seen = new HashSet<>();          // values already placed at this slot

        for (int i = index; i < nums.length; i++) {
            if (seen.contains(nums[i])) continue;     // duplicate subtree
            seen.add(nums[i]);

            swap(nums, index, i);
            backtrack(nums, index + 1);
            swap(nums, index, i);                     // undo
        }
    }

    private void swap(int[] nums, int i, int j) {
        int t = nums[i]; nums[i] = nums[j]; nums[j] = t;
    }
}
