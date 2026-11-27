import java.util.*;

public class Kosaraju {
    private List<List<Integer>> adj, revAdj;

    /**
     * @param n     number of vertices (0..n-1)
     * @param edges directed edges [from, to]
     * @return      the strongly connected components
     */
    public List<List<Integer>> scc(int n, int[][] edges) {
        adj = new ArrayList<>();
        revAdj = new ArrayList<>();

        for (int i = 0; i < n; i++) { adj.add(new ArrayList<>()); revAdj.add(new ArrayList<>()); }
        for (int[] e : edges) {
            adj.get(e[0]).add(e[1]);
            revAdj.get(e[1]).add(e[0]);              // transpose, built up front
        }

        boolean[] visited = new boolean[n];
        Deque<Integer> finishOrder = new ArrayDeque<>();

        for (int i = 0; i < n; i++) {                // Pass 1: finish order
            if (!visited[i]) fillOrder(i, visited, finishOrder);
        }

        Arrays.fill(visited, false);
        List<List<Integer>> components = new ArrayList<>();

        while (!finishOrder.isEmpty()) {             // Pass 2: walk the transpose
            int v = finishOrder.pop();
            if (!visited[v]) {
                List<Integer> comp = new ArrayList<>();
                dfsTransposed(v, visited, comp);
                components.add(comp);
            }
        }

        return components;
    }

    private void fillOrder(int v, boolean[] visited, Deque<Integer> stack) {
        visited[v] = true;

        for (int n : adj.get(v)) if (!visited[n]) fillOrder(n, visited, stack);
        stack.push(v);                               // finished -> push
    }

    private void dfsTransposed(int v, boolean[] visited, List<Integer> comp) {
        visited[v] = true;
        comp.add(v);

        for (int n : revAdj.get(v)) if (!visited[n]) dfsTransposed(n, visited, comp);
    }
}
