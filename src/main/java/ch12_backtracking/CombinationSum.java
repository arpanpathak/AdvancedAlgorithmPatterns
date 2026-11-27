import java.util.*;

public class CombinationSum {
    /**
     * @param candidates distinct positive numbers (unlimited use each)
     * @param target     sum to reach
     * @return           all combinations summing to target
     */
    public List<List<Integer>> combinationSum(int[] candidates, int target) {
        List<List<Integer>> result = new ArrayList<>();
        dfs(0, target, new ArrayList<>(), candidates, result);
        return result;
    }

    private void dfs(int start, int remaining, List<Integer> current,
                     int[] candidates, List<List<Integer>> result) {
        if (remaining == 0) { result.add(new ArrayList<>(current)); return; }   // valid
        if (remaining < 0 || start >= candidates.length) return;

        current.add(candidates[start]);
        dfs(start, remaining - candidates[start], current, candidates, result); // include: same index
        current.remove(current.size() - 1);
        dfs(start + 1, remaining, current, candidates, result);                 // exclude: next index
    }
}
