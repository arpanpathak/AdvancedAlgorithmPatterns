import java.util.*;

public class MaximumPathQualityOfAGraph {
    private static class Edge { int node, time; Edge(int n, int t) { node = n; time = t; } }

    private List<List<Edge>> graph;
    private int[] values;
    private int maxTime, best;

    private void dfs(int node, int time, int quality) {
        if (time > maxTime) return;
        if (node == 0) best = Math.max(best, quality);

        for (Edge e : graph.get(node)) {
            int nt = time + e.time;
            if (nt > maxTime) continue;

            if (values[e.node] > 0 || ...) { }   // values counted once via a visited set
        }
    }
}
