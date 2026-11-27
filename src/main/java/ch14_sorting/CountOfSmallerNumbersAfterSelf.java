import java.util.*;

public class CountOfSmallerNumbersAfterSelf {
    private int[] tree;

    private void update(int i, int delta) {
        while (i < tree.length) { tree[i] += delta; i += i & -i; }
    }

    private int query(int i) {
        int sum = 0;

        while (i > 0) { sum += tree[i]; i -= i & -i; }
        return sum;
    }

    /**
     * @param nums input array
     * @return     count of smaller elements to the right for each position
     */
    public List<Integer> countSmaller(int[] nums) {
        int[] sorted = nums.clone();
        Arrays.sort(sorted);

        Map<Integer, Integer> rank = new HashMap<>();
        int r = 1;

        for (int v : sorted) if (!rank.containsKey(v)) rank.put(v, r++);

        tree = new int[r];
        Integer[] res = new Integer[nums.length];

        for (int i = nums.length - 1; i >= 0; i--) {
            int rk = rank.get(nums[i]);
            res[i] = query(rk - 1);          // strictly smaller
            update(rk, 1);
        }

        return Arrays.asList(res);
    }
}
