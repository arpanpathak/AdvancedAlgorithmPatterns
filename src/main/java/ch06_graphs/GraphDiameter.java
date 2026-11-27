import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Queue;

public class GraphDiameter {
    public int computeGraphDiameter(Map<Integer, List<Integer>> graph) {
        if (graph == null || graph.isEmpty()) {
            return 0;
        }

        int diameter = 0;

        for (int startNode : graph.keySet()) {
            diameter = Math.max(diameter, bfsEccentricity(graph, startNode));
        }

        return diameter;
    }

    private int bfsEccentricity(Map<Integer, List<Integer>> graph, int startNode) {
        Map<Integer, Integer> distances = new HashMap<>();
        Queue<Integer> queue = new ArrayDeque<>();
        distances.put(startNode, 0);
        queue.offer(startNode);

        int maxDist = 0;

        while (!queue.isEmpty()) {
            int u = queue.poll();
            int distU = distances.get(u);

            List<Integer> neighbors = graph.get(u);
            if (neighbors == null) {
                continue;
            }

            for (int v : neighbors) {
                if (!distances.containsKey(v)) {
                    int nextDist = distU + 1;
                    distances.put(v, nextDist);
                    maxDist = Math.max(maxDist, nextDist);
                    queue.offer(v);
                }
            }
        }

        return maxDist;
    }
}
