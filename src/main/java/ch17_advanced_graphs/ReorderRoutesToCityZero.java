import java.util.*;

public class ReorderRoutesToCityZero {
    private List<List<int[]>> graph;
    private int changes = 0;

    /**
     * @param n           number of cities
     * @param connections directed roads [from, to]
     * @return            minimum roads to reverse so every city reaches 0
     */
    public int minReorder(int n, int[][] connections) {
        graph = new ArrayList<>();

        for (int i = 0; i < n; i++) graph.add(new ArrayList<>());

        for (int[] edge : connections) {
            graph.get(edge[0]).add(edge);    // forward endpoint
            graph.get(edge[1]).add(edge);    // backward endpoint
        }

        dfs(0, new boolean[n]);
        return changes;
    }

    private void dfs(int city, boolean[] visited) {
        visited[city] = true;

        for (int[] edge : graph.get(city)) {
            int neighbor = (edge[0] == city) ? edge[1] : edge[0];
            if (!visited[neighbor]) {
                if (edge[0] == city) changes++;   // edge points away from 0: must flip
                dfs(neighbor, visited);
            }
        }
    }
}
