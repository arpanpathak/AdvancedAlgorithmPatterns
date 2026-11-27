import java.util.*;

public class EvaluateDivision {
    /**
     * @param equations pairs defining ratios
     * @param values    a / b = values[i]
     * @param queries   x / y to evaluate
     * @return          answers, -1.0 if undeterminable
     */
    public double[] calcEquation(List<List<String>> equations, double[] values,
                                 List<List<String>> queries) {
        Map<String, Map<String, Double>> graph = new HashMap<>();

        for (int i = 0; i < equations.size(); i++) {
            String u = equations.get(i).get(0), v = equations.get(i).get(1);
            graph.computeIfAbsent(u, k -> new HashMap<>()).put(v, values[i]);
            graph.computeIfAbsent(v, k -> new HashMap<>()).put(u, 1.0 / values[i]);
        }

        double[] result = new double[queries.size()];

        for (int i = 0; i < queries.size(); i++) {
            result[i] = bfs(graph, queries.get(i).get(0), queries.get(i).get(1));
        }

        return result;
    }

    private double bfs(Map<String, Map<String, Double>> graph, String start, String target) {
        if (!graph.containsKey(start) || !graph.containsKey(target)) return -1.0;
        if (start.equals(target)) return 1.0;

        Deque<Object[]> queue = new ArrayDeque<>();      // {node, product}
        queue.add(new Object[]{start, 1.0});
        Set<String> visited = new HashSet<>();
        visited.add(start);

        while (!queue.isEmpty()) {
            Object[] state = queue.poll();
            String node = (String) state[0];
            double product = (double) state[1];
            if (node.equals(target)) return product;

            for (Map.Entry<String, Double> e : graph.get(node).entrySet()) {
                if (visited.add(e.getKey())) {
                    queue.add(new Object[]{e.getKey(), product * e.getValue()});
                }
            }
        }

        return -1.0;
    }
}
