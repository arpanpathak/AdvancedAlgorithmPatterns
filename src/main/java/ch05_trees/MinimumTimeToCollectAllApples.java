import java.util.*;

public class MinimumTimeToCollectAllApples {
    private List<List<Integer>> graph;

    private int dfs(int node, int parent, List<Boolean> hasApple) {
        int total = 0;

        for (int child : graph.get(node)) {
            if (child == parent) continue;

            int childTime = dfs(child, node, hasApple);

            if (childTime > 0 || hasApple.get(child)) {
                total += childTime + 2;
            }
        }

        return total;
    }

    /**
     * @param n        node count
     * @param edges    tree edges
     * @param hasApple apple flags
     * @return         minimum traversal time
     */
    public int minTime(int n, int[][] edges, List<Boolean> hasApple) {
        graph = new ArrayList<>();

        for (int i = 0; i < n; i++) graph.add(new ArrayList<>());

        for (int[] e : edges) {
            graph.get(e[0]).add(e[1]);
            graph.get(e[1]).add(e[0]);
        }

        return dfs(0, -1, hasApple);
    }
}
