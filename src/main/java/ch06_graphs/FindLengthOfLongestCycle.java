import java.util.*;

public class FindLengthOfLongestCycle {
    private int[] color;   // 0 unvisited, 1 visiting, 2 visited
    private Map<Integer, Integer> dist = new HashMap<>();
    private int best = -1;

    private void dfs(int node, int d, int[] edges) {
        if (color[node] == 2) return;

        if (color[node] == 1) {
            best = Math.max(best, d - dist.get(node));
            return;
        }

        color[node] = 1;
        dist.put(node, d);
        if (edges[node] != -1) dfs(edges[node], d + 1, edges);
        color[node] = 2;
    }

    /**
     * @param edges functional graph edges
     * @return      longest cycle length, or -1
     */
    public int longestCycle(int[] edges) {
        color = new int[edges.length];
        best = -1;

        for (int i = 0; i < edges.length; i++) if (color[i] == 0) dfs(i, 0, edges);
        return best;
    }
}
