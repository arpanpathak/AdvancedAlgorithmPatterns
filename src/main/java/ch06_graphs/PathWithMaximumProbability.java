import java.util.*;

public class PathWithMaximumProbability {
    private static class Edge { int to; double p; Edge(int t, double p) { to = t; p = p; } }

    /**
     * @param n          node count
     * @param edges      undirected edges
     * @param succProb   edge probabilities
     * @param start_node start
     * @param end_node   end
     * @return           max path probability
     */
    public double maxProbability(int n, int[][] edges, double[] succProb,
                                 int start_node, int end_node) {
        List<List<Edge>> graph = new ArrayList<>();

        for (int i = 0; i < n; i++) graph.add(new ArrayList<>());

        for (int i = 0; i < edges.length; i++) {
            graph.get(edges[i][0]).add(new Edge(edges[i][1], succProb[i]));
            graph.get(edges[i][1]).add(new Edge(edges[i][0], succProb[i]));
        }

        double[] probs = new double[n];
        PriorityQueue<Edge> pq = new PriorityQueue<>((a, b) -> Double.compare(b.p, a.p));
        probs[start_node] = 1.0;
        pq.offer(new Edge(start_node, 1.0));

        while (!pq.isEmpty()) {
            Edge cur = pq.poll();
            if (cur.to == end_node) return cur.p;

            for (Edge e : graph.get(cur.to)) {
                double np = cur.p * e.p;
                if (np > probs[e.to]) {
                    probs[e.to] = np;
                    pq.offer(new Edge(e.to, np));
                }
            }
        }

        return 0.0;
    }
}
