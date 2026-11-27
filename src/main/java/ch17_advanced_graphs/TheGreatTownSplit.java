import java.util.*;

public class TheGreatTownSplit {
    private List<Integer>[] children;
    private long[] population;
    private long total, minDiff = Long.MAX_VALUE;

    private long dfs(int node, int parent) {
        long sum = population[node];

        for (int child : children[node]) {
            if (child != parent) sum += dfs(child, node);
        }

        if (parent != -1) {
            minDiff = Math.min(minDiff, Math.abs(total - 2 * sum));
        }

        return sum;
    }

    /**
     * @param n     region count
     * @param edges tree edges (0-based)
     * @param pops  region populations
     * @return      minimum population difference after one cut
     */
    public long minDifference(int n, int[][] edges, long[] pops) {
        children = new ArrayList[n];

        for (int i = 0; i < n; i++) children[i] = new ArrayList<>();

        for (int[] e : edges) {
            children[e[0]].add(e[1]);
            children[e[1]].add(e[0]);
        }

        population = pops;
        total = 0;

        for (long p : pops) total += p;
        minDiff = Long.MAX_VALUE;

        dfs(0, -1);
        return minDiff;
    }
}
