import java.util.*;

public class ParallelCoursesII {
    private Map<Integer, Integer> memo = new HashMap<>();
    private int n, k;
    private int[] prereqs;

    private int solve(int finished) {
        if (finished == (1 << n) - 1) return 0;
        if (memo.containsKey(finished)) return memo.get(finished);

        int available = 0;

        for (int i = 0; i < n; i++) {
            if ((finished & (1 << i)) == 0 && (finished & prereqs[i]) == prereqs[i]) {
                available |= (1 << i);
            }
        }

        if (Integer.bitCount(available) <= k) {
            return memo.put(finished, 1 + solve(finished | available));
        }

        int best = Integer.MAX_VALUE;

        for (int sub = available; sub > 0; sub = (sub - 1) & available) {
            if (Integer.bitCount(sub) <= k) {
                best = Math.min(best, 1 + solve(finished | sub));
            }
        }

        return memo.put(finished, best);
    }

    /**
     * @param n            course count
     * @param dependencies prerequisite pairs
     * @param k            semester cap
     * @return             min semesters
     */
    public int minNumberOfSemesters(int n, int[][] dependencies, int k) {
        this.n = n;
        this.k = k;
        prereqs = new int[n];

        for (int[] d : dependencies) {
            prereqs[d[1] - 1] |= (1 << (d[0] - 1));    // bit i = course i's prerequisite set
        }

        return solve(0);
    }
}
