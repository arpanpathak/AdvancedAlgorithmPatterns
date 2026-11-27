import java.util.*;

public class Combinations {
    private int n, k;
    private List<List<Integer>> result = new ArrayList<>();

    private void backtrack(int start, List<Integer> current) {
        if (current.size() == k) {
            result.add(new ArrayList<>(current));
            return;
        }

        for (int i = start; i <= n; i++) {
            current.add(i);
            backtrack(i + 1, current);
            current.remove(current.size() - 1);
        }
    }

    /**
     * @param n upper bound
     * @param k combination size
     * @return  all k-combinations of 1..n
     */
    public List<List<Integer>> combine(int n, int k) {
        this.n = n;
        this.k = k;
        result = new ArrayList<>();
        backtrack(1, new ArrayList<>());
        return result;
    }
}
