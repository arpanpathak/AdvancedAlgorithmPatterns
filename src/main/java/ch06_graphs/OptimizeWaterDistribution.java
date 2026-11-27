import java.util.*;

public class OptimizeWaterDistribution {
    private static class Edge {
        int node, cost;
        Edge(int node, int cost) { this.node = node; this.cost = cost; }
    }

    /**
     * @param n     house count
     * @param wells well costs
     * @param pipes pipe edges
     * @return      min water cost
     */
    public int minCostToSupplyWater(int n, int[] wells, int[][] pipes) {
        List<List<Edge>> graph = new ArrayList<>();

        for (int i = 0; i <= n; i++) graph.add(new ArrayList<>());

        for (int i = 0; i < n; i++) graph.get(0).add(new Edge(i + 1, wells[i]));
        for (int[] p : pipes) {
            graph.get(p[0]).add(new Edge(p[1], p[2]));
            graph.get(p[1]).add(new Edge(p[0], p[2]));
        }

        PriorityQueue<Edge> pq = new PriorityQueue<>((a, b) -> a.cost - b.cost);
        boolean[] visited = new boolean[n + 1];
        pq.offer(new Edge(0, 0));

        int total = 0;

        while (!pq.isEmpty()) {
            Edge e = pq.poll();
            if (visited[e.node]) continue;

            visited[e.node] = true;
            total += e.cost;

            for (Edge next : graph.get(e.node)) {
                if (!visited[next.node]) pq.offer(next);
            }
        }

        return total;
    }
}
