import java.util.*;

public class CombinationSumIII {
    /**
     * @param k how many numbers
     * @param n target sum
     * @return  all k distinct 1..9 numbers summing to n
     */
    public List<List<Integer>> combinationSum3(int k, int n) {
        List<List<Integer>> result = new ArrayList<>();
        dfs(k, n, 1, new ArrayList<>(), result);
        return result;
    }

    private void dfs(int k, int remaining, int start, List<Integer> cur, List<List<Integer>> result) {
        if (cur.size() == k && remaining == 0) {
            result.add(new ArrayList<>(cur));
            return;
        }

        for (int i = start; i <= 9; i++) {
            if (remaining - i < 0) break;       // prune: too big
            cur.add(i);
            dfs(k, remaining - i, i + 1, cur, result);
            cur.remove(cur.size() - 1);         // undo
        }
    }
}
