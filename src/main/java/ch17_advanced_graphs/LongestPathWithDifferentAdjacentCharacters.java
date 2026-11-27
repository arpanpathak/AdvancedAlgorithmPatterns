import java.util.*;

public class LongestPathWithDifferentAdjacentCharacters {
    private List<Integer>[] children;
    private String s;
    private int best = 1;

    private int dfs(int node) {
        int maxDepth = 1;

        for (int child : children[node]) {
            int childDepth = dfs(child);

            if (s.charAt(child) != s.charAt(node)) {
                best = Math.max(best, maxDepth + childDepth);
                maxDepth = Math.max(maxDepth, childDepth + 1);
            }
        }

        return maxDepth;
    }

    /**
     * @param parent parent array (-1 = root)
     * @param s      node characters
     * @return       longest path with differing adjacent chars
     */
    public int longestPath(int[] parent, String s) {
        this.s = s;
        int n = parent.length;
        children = new ArrayList[n];

        for (int i = 0; i < n; i++) children[i] = new ArrayList<>();

        for (int i = 1; i < n; i++) children[parent[i]].add(i);

        dfs(0);
        return best;
    }
}
