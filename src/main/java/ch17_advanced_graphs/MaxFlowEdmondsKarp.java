import java.util.*;

public class MaxFlowEdmondsKarp {
    /**
     * @param graph  capacity matrix (directed)
     * @param source source node
     * @param sink   sink node
     * @return       maximum flow
     */
    public int maxFlow(int[][] graph, int source, int sink) {
        int n = graph.length;
        int[][] residual = new int[n][];

        for (int i = 0; i < n; i++) residual[i] = graph[i].clone();
        int[] parent = new int[n];
        int flow = 0;

        while (true) {
            Arrays.fill(parent, -1);
            parent[source] = source;
            Deque<Integer> queue = new ArrayDeque<>();
            queue.add(source);

            while (!queue.isEmpty() && parent[sink] == -1) {
                int u = queue.poll();

                for (int v = 0; v < n; v++) {
                    if (parent[v] == -1 && residual[u][v] > 0) {
                        parent[v] = u;
                        queue.add(v);
                    }
                }
            }
            if (parent[sink] == -1) break;               // no augmenting path

            int bottleneck = Integer.MAX_VALUE;          // min capacity along the path

            for (int v = sink; v != source; v = parent[v])
                bottleneck = Math.min(bottleneck, residual[parent[v]][v]);

            for (int v = sink; v != source; v = parent[v]) {
                residual[parent[v]][v] -= bottleneck;    // forward: consume
                residual[v][parent[v]] += bottleneck;    // reverse: undo capacity
            }
            flow += bottleneck;
        }

        return flow;
    }
}
