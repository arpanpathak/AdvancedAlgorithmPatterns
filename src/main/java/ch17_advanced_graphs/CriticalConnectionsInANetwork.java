import java.util.*;

public class CriticalConnectionsInANetwork {
    private List<List<Integer>> graph;
    private List<List<Integer>> result;
    private int[] label, low;
    private boolean[] visited;
    private int depth;

    /**
     * @param n           number of servers
     * @param connections undirected edges
     * @return            all bridges (critical connections)
     */
    public List<List<Integer>> criticalConnections(int n, List<List<Integer>> connections) {
        graph = new ArrayList<>();

        for (int i = 0; i < n; i++) graph.add(new ArrayList<>());
        for (List<Integer> e : connections) {
            graph.get(e.get(0)).add(e.get(1));
            graph.get(e.get(1)).add(e.get(0));
        }

        result = new ArrayList<>();
        label = new int[n]; low = new int[n];
        visited = new boolean[n];
        depth = 0;

        dfs(0, -1);
        return result;
    }

    private void dfs(int node, int parent) {
        visited[node] = true;
        label[node] = low[node] = depth++;

        for (int next : graph.get(node)) {
            if (next == parent) continue;

            if (!visited[next]) {
                dfs(next, node);

                if (label[node] < low[next]) {             // bridge!
                    result.add(List.of(node, next));
                }
                low[node] = Math.min(low[node], low[next]);
            } else {
                low[node] = Math.min(low[node], label[next]);   // back edge
            }
        }
    }
}
