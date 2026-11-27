import java.util.*;

public class FindArticulationPoints {
    private List<Integer>[] g;
    private int[] label, low;
    private int time = 0;

    private void dfs(int u, int parent, Set<Integer> cuts) {
        label[u] = low[u] = time++;
        int children = 0;

        for (int v : g[u]) {
            if (v == parent) continue;

            if (label[v] == -1) {
                children++;
                dfs(v, u, cuts);
                low[u] = Math.min(low[u], low[v]);

                if (parent == -1 && children >= 2) cuts.add(u);
                if (parent != -1 && low[v] >= label[u]) cuts.add(u);
            } else {
                low[u] = Math.min(low[u], label[v]);
            }
        }
    }

    /**
     * @param n           vertex count
     * @param connections undirected edges
     * @return            articulation points
     */
    @SuppressWarnings("unchecked")
    public List<Integer> findCutVertices(int n, List<List<Integer>> connections) {
        g = new ArrayList[n];

        for (int i = 0; i < n; i++) g[i] = new ArrayList<>();
        label = new int[n];
        low = new int[n];
        Arrays.fill(label, -1);

        for (List<Integer> e : connections) {
            g[e.get(0)].add(e.get(1));
            g[e.get(1)].add(e.get(0));
        }

        Set<Integer> cuts = new HashSet<>();

        for (int i = 0; i < n; i++) if (label[i] == -1) dfs(i, -1, cuts);
        return new ArrayList<>(cuts);
    }
}
